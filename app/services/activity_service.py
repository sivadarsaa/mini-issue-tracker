from uuid import UUID

from app.core.exceptions import NotFoundException
from app.core.permissions import ensure_project_access
from app.models.activity import IssueActivity
from app.models.issue import Issue
from app.models.project import Project
from app.models.user import User
from app.schemas.activity import ActivityResponse
from app.schemas.common import PaginatedResponse
from app.schemas.user import build_user_public
from app.utils.pagination import PaginationParams, build_paginated_response


def build_activity_response(activity: IssueActivity) -> ActivityResponse:
    return ActivityResponse(
        id=activity.id,
        issue_id=activity.issue_id,
        actor=build_user_public(activity.actor),
        field=activity.field,
        old_value=activity.old_value,
        new_value=activity.new_value,
        created_at=activity.created_at,
    )


class ActivityService:
    async def list_issue_activity(
        self,
        project_id: UUID,
        issue_id: UUID,
        current_user: User,
        pagination: PaginationParams,
    ) -> PaginatedResponse[ActivityResponse]:
        project = await Project.get_or_none(id=project_id).prefetch_related("members")
        if project is None:
            raise NotFoundException("Project not found.")
        await ensure_project_access(project, current_user)

        issue = await Issue.get_or_none(id=issue_id, project_id=project_id, archived=False)
        if issue is None:
            raise NotFoundException("Issue not found.")

        queryset = IssueActivity.filter(issue_id=issue_id).order_by("-created_at").select_related(
            "actor"
        )
        total = await queryset.count()
        activities = await queryset.offset(pagination.offset).limit(pagination.page_size)
        data = [build_activity_response(activity) for activity in activities]
        return build_paginated_response(data=data, total=total, pagination=pagination)


activity_service = ActivityService()
