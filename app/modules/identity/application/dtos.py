from dataclasses import dataclass
from uuid import UUID


@dataclass
class RegisterInput:
    email: str
    password: str
    full_name: str


@dataclass
class LoginInput:
    email: str
    password: str


@dataclass
class UserDTO:
    id: UUID
    email: str
    full_name: str
    is_active: bool
    is_superuser: bool


@dataclass
class TokensDTO:
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
