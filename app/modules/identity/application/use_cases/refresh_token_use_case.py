from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.modules.identity.application.dtos import TokensDTO
from app.modules.identity.infra.repositories.user_repository import UserRepository


class RefreshTokenUseCase:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)

    def execute(self, refresh_token: str) -> TokensDTO:
        try:
            payload = jwt.decode(
                refresh_token, settings.secret_key, algorithms=[settings.algorithm]
            )
        except jwt.ExpiredSignatureError:
            raise ValueError("Refresh token expirado")
        except jwt.InvalidTokenError:
            raise ValueError("Refresh token invalido")

        if payload.get("type") != "refresh":
            raise ValueError("Token nao e do tipo refresh")

        user_id = payload.get("sub")
        user = self.repository.find_by_id(user_id)
        if not user or not user.is_active:
            raise ValueError("Usuario nao encontrado ou inativo")

        now = datetime.now(timezone.utc)

        new_access = jwt.encode(
            {
                "sub": str(user.id),
                "type": "access",
                "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
            },
            settings.secret_key,
            algorithm=settings.algorithm,
        )

        new_refresh = jwt.encode(
            {
                "sub": str(user.id),
                "type": "refresh",
                "exp": now + timedelta(days=settings.refresh_token_expire_days),
            },
            settings.secret_key,
            algorithm=settings.algorithm,
        )

        return TokensDTO(access_token=new_access, refresh_token=new_refresh)
