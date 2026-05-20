from uuid import UUID

from tortoise.expressions import Q

from app.core.exceptions import BadRequestException, NotFoundException
from app.core.permissions import ensure_project_access, ensure_project_owner
from app.models.project import Project
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.project import (
    ProjectCreateRequest,
    ProjectMemberAddRequest,
    ProjectResponse,
)
from app.schemas.user import build_user_public
from app.utils.pagination import PaginationParams, build_paginated_response


def build_project_response(project: Project, members: list[User]) -> ProjectResponse:
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        owner=build_user_public(project.owner),
        members=[build_user_public(member) for member in members],
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


class ProjectService:
    async def create_project(self, payload: ProjectCreateRequest, current_user: User) -> ProjectResponse:
        project = await Project.create(
            name=payload.name,
            description=payload.description,
            owner=current_user,
        )
        await project.members.add(current_user)
        await project.fetch_related("owner", "members")
        members = list(project.members.related_objects)
        return build_project_response(project, members)

    async def list_projects(
        self,
        current_user: User,
        pagination: PaginationParams,
    ) -> PaginatedResponse[ProjectResponse]:
        queryset = (
            Project.filter(Q(owner_id=current_user.id) | Q(members__id=current_user.id))
            .distinct()
            .select_related("owner")
            .prefetch_related("members")
            .order_by("-created_at")
        )
        total = await queryset.count()
        projects = await queryset.offset(pagination.offset).limit(pagination.page_size)

        data = [
            build_project_response(project, list(project.members.related_objects))
            for project in projects
        ]
        return build_paginated_response(data=data, total=total, pagination=pagination)

    async def get_project(self, project_id: UUID, current_user: User) -> ProjectResponse:
        project = await Project.get_or_none(id=project_id).select_related("owner").prefetch_related(
            "members"
        )
        if project is None:
            raise NotFoundException("Project not found.")

        await ensure_project_access(project, current_user)
        return build_project_response(project, list(project.members.related_objects))

    async def add_member(
        self,
        project_id: UUID,
        payload: ProjectMemberAddRequest,
        current_user: User,
    ) -> ProjectResponse:
        project = await Project.get_or_none(id=project_id).select_related("owner").prefetch_related(
            "members"
        )
        if project is None:
            raise NotFoundException("Project not found.")

        ensure_project_owner(project, current_user)

        member = await User.get_or_none(id=payload.user_id)
        if member is None:
            raise NotFoundException("User not found.")

        await project.members.add(member)
        await project.fetch_related("owner", "members")
        return build_project_response(project, list(project.members.related_objects))

    async def remove_member(
        self,
        project_id: UUID,
        user_id: UUID,
        current_user: User,
    ) -> ProjectResponse:
        project = await Project.get_or_none(id=project_id).select_related("owner").prefetch_related(
            "members"
        )
        if project is None:
            raise NotFoundException("Project not found.")

        ensure_project_owner(project, current_user)

        member = await User.get_or_none(id=user_id)
        if member is None:
            raise NotFoundException("User not found.")
        if member.id == project.owner_id:
            raise BadRequestException("Project owner must remain a member.")

        if not await project.members.filter(id=user_id).exists():
            raise BadRequestException("User is not a member of this project.")

        await project.members.remove(member)
        await project.fetch_related("owner", "members")
        return build_project_response(project, list(project.members.related_objects))


project_service = ProjectService()
