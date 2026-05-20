from fastapi import APIRouter

from app.core.auth import CurrentUser
from app.schemas.user import UserResponse
from app.services.user_service import user_service
from app.utils.responses import error_responses

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Return the authenticated user's profile.",
    responses=error_responses(401),
)
async def get_me(current_user: CurrentUser) -> UserResponse:
    return await user_service.get_current_user_profile(current_user)
