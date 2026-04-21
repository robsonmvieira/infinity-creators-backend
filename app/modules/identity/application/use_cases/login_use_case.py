from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.modules.identity.application.dtos import LoginInput, TokensDTO
from app.modules.identity.application.password import verify_password
from app.modules.identity.infra.repositories.user_repository import UserRepository


class LoginUseCase:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)

    def execute(self, input_data: LoginInput) -> TokensDTO:
        user = self.repository.find_by_email(input_data.email)
        if not user:
            raise ValueError("Credenciais invalidas")

        if not verify_password(input_data.password, user.password_hash):
            raise ValueError("Credenciais invalidas")

        now = datetime.now(timezone.utc)

        access_token = jwt.encode(
            {
                "sub": str(user.id),
                "type": "access",
                "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
            },
            settings.secret_key,
            algorithm=settings.algorithm,
        )

        refresh_token = jwt.encode(
            {
                "sub": str(user.id),
                "type": "refresh",
                "exp": now + timedelta(days=settings.refresh_token_expire_days),
            },
            settings.secret_key,
            algorithm=settings.algorithm,
        )

        return TokensDTO(
            access_token=access_token,
            refresh_token=refresh_token,
        )
