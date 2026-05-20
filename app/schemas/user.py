from datetime import datetime
from uuid import UUID

from pydantic import ConfigDict, EmailStr

from app.schemas.common import APIModel


class UserPublic(APIModel):
    id: UUID
    email: EmailStr
    username: str

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c",
                    "email": "alex@example.com",
                    "username": "alex",
                }
            ]
        },
    )


class UserResponse(UserPublic):
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c",
                    "email": "alex@example.com",
                    "username": "alex",
                    "created_at": "2026-05-20T02:09:00.619418Z",
                    "updated_at": "2026-05-20T02:09:00.619418Z",
                }
            ]
        },
    )


def build_user_public(user: object) -> UserPublic:
    return UserPublic.model_validate(user)


def build_user_response(user: object) -> UserResponse:
    return UserResponse.model_validate(user)
