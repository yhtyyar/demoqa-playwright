"""Pydantic-схемы ответов Book Store API.

Ответ, не совпадающий со схемой (нет поля, другой тип), падает на
`model_validate` — так контракт API проверяется отдельно от бизнес-логики.
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class Book(BaseModel):
    model_config = ConfigDict(extra="forbid")

    isbn: str = Field(pattern=r"^\d{13}$")
    title: str
    subTitle: str
    author: str
    publish_date: datetime
    publisher: str
    pages: int = Field(gt=0)
    description: str
    website: str


class BookList(BaseModel):
    books: List[Book]


class CreatedUser(BaseModel):
    userID: str
    username: str
    books: List[Book]


class UserProfile(BaseModel):
    userId: str
    username: str
    books: List[Book]


class Token(BaseModel):
    token: Optional[str]
    expires: Optional[datetime]
    status: str
    result: str


class ApiError(BaseModel):
    code: str
    message: str
