"""Authentication and user management service."""

from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User, UserRole
from app.schemas.auth import Token, UserCreate, UserOut


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, payload: UserCreate) -> User:
        existing = self.db.query(User).filter(User.email == payload.email.lower()).first()
        if existing:
            raise ValueError("Email already registered")

        # Only allow customer self-registration; elevated roles via seed/admin.
        role = payload.role if payload.role == UserRole.CUSTOMER else UserRole.CUSTOMER

        user = User(
            name=payload.name.strip(),
            email=payload.email.lower(),
            hashed_password=get_password_hash(payload.password),
            role=role,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def authenticate(self, email: str, password: str) -> User:
        user = self.db.query(User).filter(User.email == email.lower()).first()
        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Incorrect email or password")
        return user

    def create_token_response(self, user: User) -> Token:
        token = create_access_token(
            subject=user.email,
            extra_claims={"role": user.role.value, "uid": user.id},
        )
        return Token(access_token=token, user=UserOut.model_validate(user))
