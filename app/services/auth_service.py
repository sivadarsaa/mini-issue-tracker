from tortoise.expressions import Q

from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserResponse, build_user_response


class AuthService:
    async def register(self, payload: RegisterRequest) -> UserResponse:
        normalized_email = payload.email.lower()
        exists = await User.filter(
            Q(email=normalized_email) | Q(username=payload.username)
        ).first()
        if exists is not None:
            if exists.email == normalized_email:
                raise ConflictException("A user with this email already exists.")
            raise ConflictException("A user with this username already exists.")

        user = await User.create(
            email=normalized_email,
            username=payload.username,
            password_hash=hash_password(payload.password),
        )
        return build_user_response(user)

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await User.get_or_none(email=payload.email.lower())
        if user is None or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedException("Invalid email or password.")

        token, expires_at = create_access_token({"sub": str(user.id)})
        return TokenResponse(access_token=token, expires_at=expires_at)


auth_service = AuthService()
