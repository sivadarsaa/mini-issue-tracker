from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import UnauthorizedException
from app.core.security import verify_token
from app.models.user import User

bearer_scheme = HTTPBearer(
    scheme_name="BearerAuth",
    description=(
        "Paste the JWT access_token returned by POST /auth/login. "
        "Swagger will send it as: Authorization: Bearer <token>."
    ),
    auto_error=False,
)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    if credentials is None:
        raise UnauthorizedException("Not authenticated.")
    if credentials.scheme.lower() != "bearer":
        raise UnauthorizedException("Invalid authentication scheme.")

    payload = verify_token(credentials.credentials)

    try:
        user_id = UUID(payload.sub)
    except ValueError as exc:
        raise UnauthorizedException() from exc

    user = await User.get_or_none(id=user_id)
    if user is None:
        raise UnauthorizedException()
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
