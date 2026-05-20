from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.auth import CurrentUser
from app.core.dependencies import get_pagination_params
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.project import ProjectCreateRequest, ProjectMemberAddRequest, ProjectResponse
from app.services.project_service import project_service
from app.utils.pagination import PaginationParams
from app.utils.responses import error_responses

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a project",
    description="Create a new project where the authenticated user becomes both owner and initial member.",
    responses=error_responses(401, 422),
)
async def create_project(payload: ProjectCreateRequest, current_user: CurrentUser) -> ProjectResponse:
    return await project_service.create_project(payload, current_user)


@router.get(
    "",
    response_model=PaginatedResponse[ProjectResponse],
    summary="List accessible projects",
    description="Return all projects where the authenticated user is either the owner or a member.",
    responses=error_responses(401, 422),
)
async def list_projects(
    current_user: CurrentUser,
    pagination: Annotated[PaginationParams, Depends(get_pagination_params)],
):
    return await project_service.list_projects(current_user, pagination)


@router.get(
    "/{id}",
    response_model=ProjectResponse,
    summary="Get project details",
    description="Return the full details for a single accessible project.",
    responses=error_responses(401, 403, 404, 422),
)
async def get_project(id: UUID, current_user: CurrentUser) -> ProjectResponse:
    return await project_service.get_project(id, current_user)


@router.post(
    "/{id}/members",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a project member",
    description="Add a user to the project membership list. Only the project owner can add members.",
    responses=error_responses(401, 403, 404, 422),
)
async def add_member(
    id: UUID,
    payload: ProjectMemberAddRequest,
    current_user: CurrentUser,
) -> ProjectResponse:
    return await project_service.add_member(id, payload, current_user)


@router.delete(
    "/{id}/members/{uid}",
    response_model=ProjectResponse,
    summary="Remove a project member",
    description="Remove a project member. Only the project owner can remove members.",
    responses=error_responses(400, 401, 403, 404, 422),
)
async def remove_member(
    id: UUID,
    uid: UUID,
    current_user: CurrentUser,
) -> ProjectResponse:
    return await project_service.remove_member(id, uid, current_user)
