from fastapi import APIRouter, status

from app.schemas.auth import LoginRequest, TokenResponse, RegisterRequest
from app.schemas.user import UserResponse
from app.services.auth_service import auth_service
from app.utils.responses import error_responses

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new account, hash the password with bcrypt, and return the created user profile.",
    responses=error_responses(409, 422),
)
async def register(payload: RegisterRequest) -> UserResponse:
    return await auth_service.register(payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate a user",
    description="Validate email and password credentials and return a bearer token for subsequent requests.",
    responses=error_responses(401, 422),
)
async def login(payload: LoginRequest) -> TokenResponse:
    return await auth_service.login(payload)
