from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = 0
    message: str = "success"
    data: T


class ErrorResponse(BaseModel):
    code: int
    message: str
    detail: str | list[dict[str, object]]


class RootResponse(BaseModel):
    name: str
    env: str
    docs: str


class HealthResponse(BaseModel):
    status: str
