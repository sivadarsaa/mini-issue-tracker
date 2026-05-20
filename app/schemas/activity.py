from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.user import UserPublic


class ActivityResponse(BaseModel):
    id: UUID
    issue_id: UUID
    actor: UserPublic
    field: str
    old_value: str | None
    new_value: str | None
    created_at: datetime

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": "f1e1fe7b-b3c3-4f7f-8e13-d1c9d1d32f7f",
                    "issue_id": "51c95e3d-9b7b-4ff4-90f4-37c71c9c2ce0",
                    "actor": {
                        "id": "5b0f1b4b-10c2-4445-b5be-9737c7e3a74c",
                        "email": "alex@example.com",
                        "username": "alex",
                    },
                    "field": "status",
                    "old_value": "TODO",
                    "new_value": "IN_PROGRESS",
                    "created_at": "2026-05-20T02:09:00.619418Z",
                }
            ]
        }
    )
