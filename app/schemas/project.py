from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserPublic


class ProjectCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=5000)

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "name": "Core Platform",
                    "description": "Internal backend work for the platform team.",
                }
            ]
        }
    )


class ProjectMemberAddRequest(BaseModel):
    user_id: UUID

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"user_id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c"}]}
    )


class ProjectResponse(BaseModel):
    id: UUID
    name: str
    description: str
    owner: UserPublic
    members: list[UserPublic]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": "1f7b8a3b-51d0-4a87-9c7c-bfb589d8e7a1",
                    "name": "Core Platform",
                    "description": "Internal backend work for the platform team.",
                    "owner": {
                        "id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c",
                        "email": "alex@example.com",
                        "username": "alex",
                    },
                    "members": [
                        {
                            "id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c",
                            "email": "alex@example.com",
                            "username": "alex",
                        }
                    ],
                    "created_at": "2026-05-20T02:09:00.619418Z",
                    "updated_at": "2026-05-20T02:09:00.619418Z",
                }
            ]
        }
    )
