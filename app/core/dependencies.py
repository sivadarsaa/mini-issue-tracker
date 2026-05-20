from datetime import date
from typing import Literal
from uuid import UUID

from fastapi import Query

from app.schemas.issue import IssueQueryParams
from app.utils.enums import IssuePriority, IssueStatus
from app.utils.pagination import PaginationParams


def get_pagination_params(
    page: int = Query(default=1, ge=1, description="Page number."),
    page_size: int = Query(
        default=20,
        ge=1,
        le=100,
        description="Number of items per page.",
    ),
) -> PaginationParams:
    return PaginationParams(page=page, page_size=page_size)


def get_issue_query_params(
    status: IssueStatus | None = Query(default=None, description="Filter by issue status."),
    priority: IssuePriority | None = Query(default=None, description="Filter by issue priority."),
    assignee_id: UUID | None = Query(default=None, description="Filter by assignee ID."),
    due_before: date | None = Query(default=None, description="Filter issues due before a date."),
    due_after: date | None = Query(default=None, description="Filter issues due after a date."),
    sort_by: Literal["created_at", "due_date", "priority", "status"] = Query(
        default="created_at",
        description="Sort issues by a supported field.",
    ),
    order: Literal["asc", "desc"] = Query(default="desc", description="Sort order."),
) -> IssueQueryParams:
    return IssueQueryParams(
        status=status,
        priority=priority,
        assignee_id=assignee_id,
        due_before=due_before,
        due_after=due_after,
        sort_by=sort_by,
        order=order,
    )
