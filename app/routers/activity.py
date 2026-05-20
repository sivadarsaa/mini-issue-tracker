from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from app.core.auth import CurrentUser
from app.core.dependencies import get_pagination_params
from app.schemas.activity import ActivityResponse
from app.schemas.common import PaginatedResponse
from app.services.activity_service import activity_service
from app.utils.pagination import PaginationParams
from app.utils.responses import error_responses

router = APIRouter(tags=["Activity"])


@router.get(
    "/projects/{id}/issues/{iid}/activity",
    response_model=PaginatedResponse[ActivityResponse],
    summary="List issue activity",
    description="Return append-only issue activity history ordered from newest to oldest.",
    responses=error_responses(401, 403, 404, 422),
)
async def list_issue_activity(
    id: UUID,
    iid: UUID,
    current_user: CurrentUser,
    pagination: Annotated[PaginationParams, Depends(get_pagination_params)],
):
    return await activity_service.list_issue_activity(id, iid, current_user, pagination)
