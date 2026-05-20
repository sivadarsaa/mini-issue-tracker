from app.models.user import User
from app.schemas.user import UserResponse, build_user_response


class UserService:
    async def get_current_user_profile(self, user: User) -> UserResponse:
        return build_user_response(user)


user_service = UserService()
