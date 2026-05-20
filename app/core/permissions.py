from app.core.exceptions import ForbiddenException
from app.models.issue import Issue
from app.models.project import Project
from app.models.user import User


async def is_project_member(project: Project, user: User) -> bool:
    if project.owner_id == user.id:
        return True

    related_members = getattr(project.members, "related_objects", None)
    if related_members is not None:
        return any(member.id == user.id for member in related_members)

    return await project.members.filter(id=user.id).exists()


async def ensure_project_access(project: Project, user: User) -> None:
    if not await is_project_member(project, user):
        raise ForbiddenException("You do not have access to this project.")


def ensure_project_owner(project: Project, user: User) -> None:
    if project.owner_id != user.id:
        raise ForbiddenException("Only the project owner can perform this action.")


def ensure_issue_delete_permission(issue: Issue, project: Project, user: User) -> None:
    if issue.reporter_id != user.id and project.owner_id != user.id:
        raise ForbiddenException("Only the issue reporter or project owner can archive this issue.")
