from dataclasses import dataclass
from typing import TypeVar

from app.schemas.common import PaginatedResponse

T = TypeVar("T")


@dataclass(slots=True)
class PaginationParams:
    page: int = 1
    page_size: int = 20

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


def build_paginated_response(
    *,
    data: list[T],
    total: int,
    pagination: PaginationParams,
) -> PaginatedResponse[T]:
    return PaginatedResponse[T](
        data=data,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )
