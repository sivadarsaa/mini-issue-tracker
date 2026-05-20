from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(APIModel):
    message: str

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={"examples": [{"message": "Issue archived successfully."}]},
    )


class ErrorDetail(APIModel):
    code: str = Field(examples=["forbidden"])
    message: str = Field(examples=["You do not have permission to perform this action."])
    details: dict[str, object] | None = None
    timestamp: datetime


class ErrorResponse(APIModel):
    error: ErrorDetail


class PaginatedResponse(APIModel, Generic[T]):
    data: list[T]
    total: int
    page: int
    page_size: int
