from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ErrorResponse(BaseModel):
    detail: str


class MessageResponse(BaseModel):
    message: str


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    skip: int
    limit: int
    has_more: bool


COMMON_RESPONSES = {
    401: {"model": ErrorResponse, "description": "Nao autenticado"},
    422: {"model": ErrorResponse, "description": "Erro de validacao"},
}

COMMON_RESPONSES_WITH_404 = {
    **COMMON_RESPONSES,
    404: {"model": ErrorResponse, "description": "Recurso nao encontrado"},
}
