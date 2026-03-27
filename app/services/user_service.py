from sqlalchemy.orm import Session
import bcrypt
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserUpdate, UserResponse, UserListResponse
from app.exceptions.custom_exceptions import NotFoundException, DuplicateException


class UserService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def _hash_password(self, password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def _verify_password(self, plain: str, hashed: str) -> bool:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))

    def create_user(self, data: UserCreate) -> UserResponse:
        existing = self.repo.get_by_email(data.email)
        if existing:
            raise DuplicateException("User", "email", data.email)

        user = User(
            name=data.name,
            email=data.email,
            role=data.role,
            hashed_password=self._hash_password(data.password),
        )
        created = self.repo.create(user)
        return UserResponse.model_validate(created)

    def get_user(self, user_id: int) -> UserResponse:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User", user_id)
        return UserResponse.model_validate(user)

    def list_users(self, skip: int, limit: int) -> UserListResponse:
        users, total = self.repo.get_all(skip, limit)
        return UserListResponse(
            total=total,
            skip=skip,
            limit=limit,
            data=[UserResponse.model_validate(u) for u in users],
        )

    def update_user(self, user_id: int, data: UserUpdate) -> UserResponse:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User", user_id)

        if data.email and data.email != user.email:
            if self.repo.get_by_email(data.email):
                raise DuplicateException("User", "email", data.email)
            user.email = data.email

        if data.name is not None:
            user.name = data.name
        if data.role is not None:
            user.role = data.role
        if data.password is not None:
            user.hashed_password = self._hash_password(data.password)

        updated = self.repo.update(user)
        return UserResponse.model_validate(updated)

    def delete_user(self, user_id: int) -> dict:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User", user_id)
        self.repo.delete(user)
        return {"message": f"User {user_id} deleted successfully"}