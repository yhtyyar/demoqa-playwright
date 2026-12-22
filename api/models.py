"""Pydantic schemas of Book Store API responses.

A response that does not match the schema (missing field, wrong type) fails in
`model_validate`, so the API contract is checked separately from business logic.
"""

from datetime import datetime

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
    books: list[Book]


class CreatedUser(BaseModel):
    userID: str
    username: str
    books: list[Book]


class UserProfile(BaseModel):
    userId: str
    username: str
    books: list[Book]


class Token(BaseModel):
    token: str | None
    expires: datetime | None
    status: str
    result: str


class ApiError(BaseModel):
    code: str
    message: str
