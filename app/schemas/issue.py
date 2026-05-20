from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserPublic
from app.utils.enums import IssuePriority, IssueStatus


class IssueCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=10000)
    status: IssueStatus = IssueStatus.TODO
    priority: IssuePriority = IssuePriority.MEDIUM
    due_date: date | None = None
    assignee_id: UUID | None = None

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Fix login rate limiter",
                    "description": "Users are not seeing backoff headers after repeated attempts.",
                    "status": "TODO",
                    "priority": "HIGH",
                    "due_date": "2026-06-01",
                    "assignee_id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c",
                }
            ]
        }
    )


class IssueUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=10000)
    status: IssueStatus | None = None
    priority: IssuePriority | None = None
    due_date: date | None = None
    assignee_id: UUID | None = None

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "status": "IN_PROGRESS",
                    "priority": "CRITICAL",
                    "assignee_id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c",
                }
            ]
        }
    )


class IssueQueryParams(BaseModel):
    status: IssueStatus | None = None
    priority: IssuePriority | None = None
    assignee_id: UUID | None = None
    due_before: date | None = None
    due_after: date | None = None
    sort_by: Literal["created_at", "due_date", "priority", "status"] = "created_at"
    order: Literal["asc", "desc"] = "desc"


class IssueResponse(BaseModel):
    id: UUID
    title: str
    description: str
    status: IssueStatus
    priority: IssuePriority
    due_date: date | None
    project_id: UUID
    reporter: UserPublic
    assignee: UserPublic | None
    archived: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": "51c95e3d-9b7b-4ff4-90f4-37c71c9c2ce0",
                    "title": "Fix login rate limiter",
                    "description": "Users are not seeing backoff headers after repeated attempts.",
                    "status": "TODO",
                    "priority": "HIGH",
                    "due_date": "2026-06-01",
                    "project_id": "1f7b8a3b-51d0-4a87-9c7c-bfb589d8e7a1",
                    "reporter": {
                        "id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c",
                        "email": "alex@example.com",
                        "username": "alex",
                    },
                    "assignee": {
                        "id": "a53ae28d-1288-49f5-ad3c-a72561b8cdff",
                        "email": "maya@example.com",
                        "username": "maya",
                    },
                    "archived": False,
                    "created_at": "2026-05-20T02:09:00.619418Z",
                    "updated_at": "2026-05-20T02:09:00.619418Z",
                }
            ]
        }
    )
