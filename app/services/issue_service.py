from enum import Enum
from typing import Any
from uuid import UUID

from tortoise.expressions import Case, When
from tortoise.transactions import in_transaction

from app.core.exceptions import BadRequestException, NotFoundException
from app.core.permissions import ensure_issue_delete_permission, ensure_project_access, is_project_member
from app.models.activity import IssueActivity
from app.models.issue import Issue
from app.models.project import Project
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.issue import IssueCreateRequest, IssueQueryParams, IssueResponse, IssueUpdateRequest
from app.schemas.user import build_user_public
from app.utils.enums import IssuePriority, IssueStatus
from app.utils.pagination import PaginationParams, build_paginated_response

TRACKED_FIELDS = {"status", "priority", "title", "description"}


def build_issue_response(issue: Issue) -> IssueResponse:
    return IssueResponse(
        id=issue.id,
        title=issue.title,
        description=issue.description,
        status=issue.status,
        priority=issue.priority,
        due_date=issue.due_date,
        project_id=issue.project_id,
        reporter=build_user_public(issue.reporter),
        assignee=build_user_public(issue.assignee) if issue.assignee else None,
        archived=issue.archived,
        created_at=issue.created_at,
        updated_at=issue.updated_at,
    )


class IssueService:
    async def _get_project(self, project_id: UUID, current_user: User) -> Project:
        project = await Project.get_or_none(id=project_id).select_related("owner").prefetch_related(
            "members"
        )
        if project is None:
            raise NotFoundException("Project not found.")
        await ensure_project_access(project, current_user)
        return project

    async def _get_issue(self, project_id: UUID, issue_id: UUID) -> Issue:
        issue = await Issue.get_or_none(
            id=issue_id,
            project_id=project_id,
            archived=False,
        ).select_related("reporter", "assignee")
        if issue is None:
            raise NotFoundException("Issue not found.")
        return issue

    async def _validate_assignee(self, project: Project, assignee_id: UUID | None) -> User | None:
        if assignee_id is None:
            return None

        assignee = await User.get_or_none(id=assignee_id)
        if assignee is None:
            raise NotFoundException("Assignee not found.")

        if not await is_project_member(project, assignee):
            raise BadRequestException("Assignee must be a project member or the project owner.")

        return assignee

    async def create_issue(
        self,
        project_id: UUID,
        payload: IssueCreateRequest,
        current_user: User,
    ) -> IssueResponse:
        project = await self._get_project(project_id, current_user)
        assignee = await self._validate_assignee(project, payload.assignee_id)

        issue = await Issue.create(
            title=payload.title,
            description=payload.description,
            status=payload.status,
            priority=payload.priority,
            due_date=payload.due_date,
            project=project,
            reporter=current_user,
            assignee=assignee,
        )
        await issue.fetch_related("reporter", "assignee")
        return build_issue_response(issue)

    async def list_issues(
        self,
        project_id: UUID,
        current_user: User,
        pagination: PaginationParams,
        query: IssueQueryParams,
    ) -> PaginatedResponse[IssueResponse]:
        await self._get_project(project_id, current_user)

        queryset = Issue.filter(project_id=project_id, archived=False)
        if query.status is not None:
            queryset = queryset.filter(status=query.status)
        if query.priority is not None:
            queryset = queryset.filter(priority=query.priority)
        if query.assignee_id is not None:
            queryset = queryset.filter(assignee_id=query.assignee_id)
        if query.due_before is not None:
            queryset = queryset.filter(due_date__lte=query.due_before)
        if query.due_after is not None:
            queryset = queryset.filter(due_date__gte=query.due_after)

        queryset = self._apply_issue_sorting(queryset, query)
        queryset = queryset.select_related("reporter", "assignee")

        total = await queryset.count()
        issues = await queryset.offset(pagination.offset).limit(pagination.page_size)
        data = [build_issue_response(issue) for issue in issues]
        return build_paginated_response(data=data, total=total, pagination=pagination)

    async def get_issue(self, project_id: UUID, issue_id: UUID, current_user: User) -> IssueResponse:
        await self._get_project(project_id, current_user)
        issue = await self._get_issue(project_id, issue_id)
        return build_issue_response(issue)

    async def update_issue(
        self,
        project_id: UUID,
        issue_id: UUID,
        payload: IssueUpdateRequest,
        current_user: User,
    ) -> IssueResponse:
        project = await self._get_project(project_id, current_user)
        issue = await self._get_issue(project_id, issue_id)

        update_data = payload.model_dump(exclude_unset=True)
        if not update_data:
            await issue.fetch_related("reporter", "assignee")
            return build_issue_response(issue)

        changed_fields: list[str] = []
        activities: list[IssueActivity] = []
        current_assignee_id = issue.assignee_id
        new_assignee: User | None = issue.assignee

        field_map = {
            "title": "title",
            "description": "description",
            "status": "status",
            "priority": "priority",
            "due_date": "due_date",
        }

        for input_field, model_field in field_map.items():
            if input_field not in update_data:
                continue
            new_value = update_data[input_field]
            if getattr(issue, model_field) != new_value:
                if input_field in TRACKED_FIELDS:
                    activities.append(
                        IssueActivity(
                            issue_id=issue.id,
                            actor_id=current_user.id,
                            field=input_field,
                            old_value=self._stringify_activity_value(getattr(issue, model_field)),
                            new_value=self._stringify_activity_value(new_value),
                        )
                    )
                setattr(issue, model_field, new_value)
                changed_fields.append(model_field)

        if "assignee_id" in update_data:
            new_assignee = await self._validate_assignee(project, update_data["assignee_id"])
            new_assignee_id = new_assignee.id if new_assignee is not None else None
            if current_assignee_id != new_assignee_id:
                activities.append(
                    IssueActivity(
                        issue_id=issue.id,
                        actor_id=current_user.id,
                        field="assignee",
                        old_value=self._stringify_activity_value(current_assignee_id),
                        new_value=self._stringify_activity_value(new_assignee_id),
                    )
                )
                issue.assignee = new_assignee
                issue.assignee_id = new_assignee_id
                changed_fields.append("assignee_id")

        if changed_fields:
            async with in_transaction() as connection:
                await issue.save(
                    update_fields=list(dict.fromkeys(changed_fields)),
                    using_db=connection,
                )
                if activities:
                    await IssueActivity.bulk_create(activities, using_db=connection)

        await issue.fetch_related("reporter", "assignee")
        return build_issue_response(issue)

    async def delete_issue(
        self,
        project_id: UUID,
        issue_id: UUID,
        current_user: User,
    ) -> dict[str, str]:
        project = await self._get_project(project_id, current_user)
        issue = await self._get_issue(project_id, issue_id)
        ensure_issue_delete_permission(issue, project, current_user)

        if not issue.archived:
            issue.archived = True
            await issue.save(update_fields=["archived"])

        return {"message": "Issue archived successfully."}

    @staticmethod
    def _stringify_activity_value(value: Any) -> str | None:
        if value is None:
            return None
        if isinstance(value, Enum):
            return str(value.value)
        return str(value)

    @staticmethod
    def _apply_issue_sorting(queryset, query: IssueQueryParams):
        sort_prefix = "" if query.order == "asc" else "-"
        if query.sort_by == "priority":
            return queryset.annotate(
                priority_rank=Case(
                    When(priority=IssuePriority.LOW, then=1),
                    When(priority=IssuePriority.MEDIUM, then=2),
                    When(priority=IssuePriority.HIGH, then=3),
                    When(priority=IssuePriority.CRITICAL, then=4),
                    default=99,
                )
            ).order_by(f"{sort_prefix}priority_rank", f"{sort_prefix}created_at")

        if query.sort_by == "status":
            return queryset.annotate(
                status_rank=Case(
                    When(status=IssueStatus.TODO, then=1),
                    When(status=IssueStatus.IN_PROGRESS, then=2),
                    When(status=IssueStatus.DONE, then=3),
                    default=99,
                )
            ).order_by(f"{sort_prefix}status_rank", f"{sort_prefix}created_at")

        return queryset.order_by(f"{sort_prefix}{query.sort_by}", f"{sort_prefix}created_at")


issue_service = IssueService()
