"""Shared response envelope and pagination schemas."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ApiResponse[T](BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: bool = True
    message: str = "Success"
    data: T | dict[str, Any] = Field(default_factory=dict)


class Page[T](BaseModel):
    items: list[T]
    total: int
    page: int
    page_size: int
