from sqlalchemy.orm import Session
from app.models import User
from app.schemas import UserCreate
from app.services.user_service import UserService
from app.core.security import verify_password, create_access_token, create_refresh_token


class AuthService:
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> User:
        user = UserService.get_user_by_email(db, email)
        if not user or not verify_password(password, user.password_hash):
            return None
        return user

    @staticmethod
    def register_user(db: Session, user_data: UserCreate) -> User:
        existing_user = UserService.get_user_by_email(db, user_data.email)
        if existing_user:
            return None
        return UserService.create_user(db, user_data)

    @staticmethod
    def create_tokens(user: User) -> dict:
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }