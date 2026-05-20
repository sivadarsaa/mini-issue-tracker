from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.auth import CurrentUser
from app.core.dependencies import get_issue_query_params, get_pagination_params
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.issue import IssueCreateRequest, IssueQueryParams, IssueResponse, IssueUpdateRequest
from app.services.issue_service import issue_service
from app.utils.pagination import PaginationParams
from app.utils.responses import error_responses

router = APIRouter(tags=["Issues"])


@router.post(
    "/projects/{id}/issues",
    response_model=IssueResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an issue",
    description="Create a new issue inside a project. The authenticated user becomes the issue reporter.",
    responses=error_responses(400, 401, 403, 404, 422),
)
async def create_issue(
    id: UUID,
    payload: IssueCreateRequest,
    current_user: CurrentUser,
) -> IssueResponse:
    return await issue_service.create_issue(id, payload, current_user)


@router.get(
    "/projects/{id}/issues",
    response_model=PaginatedResponse[IssueResponse],
    summary="List project issues",
    description="Return a paginated list of project issues with dynamic filtering and sorting support.",
    responses=error_responses(401, 403, 404, 422),
)
async def list_issues(
    id: UUID,
    current_user: CurrentUser,
    pagination: Annotated[PaginationParams, Depends(get_pagination_params)],
    query: Annotated[IssueQueryParams, Depends(get_issue_query_params)],
):
    return await issue_service.list_issues(id, current_user, pagination, query)


@router.get(
    "/projects/{id}/issues/{iid}",
    response_model=IssueResponse,
    summary="Get issue details",
    description="Return a single issue if the current user can access the parent project.",
    responses=error_responses(401, 403, 404, 422),
)
async def get_issue(id: UUID, iid: UUID, current_user: CurrentUser) -> IssueResponse:
    return await issue_service.get_issue(id, iid, current_user)


@router.patch(
    "/projects/{id}/issues/{iid}",
    response_model=IssueResponse,
    summary="Update an issue",
    description="Partially update an issue and automatically create append-only activity logs for tracked field changes.",
    responses=error_responses(400, 401, 403, 404, 422),
)
async def update_issue(
    id: UUID,
    iid: UUID,
    payload: IssueUpdateRequest,
    current_user: CurrentUser,
) -> IssueResponse:
    return await issue_service.update_issue(id, iid, payload, current_user)


@router.delete(
    "/projects/{id}/issues/{iid}",
    response_model=MessageResponse,
    summary="Archive an issue",
    description="Soft delete an issue by marking it archived. Only the issue reporter or project owner can archive it.",
    responses=error_responses(401, 403, 404, 422),
)
async def delete_issue(id: UUID, iid: UUID, current_user: CurrentUser) -> MessageResponse:
    result = await issue_service.delete_issue(id, iid, current_user)
    return MessageResponse(**result)
