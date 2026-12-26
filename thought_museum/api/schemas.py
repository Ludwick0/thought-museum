from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ThoughtInput(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=10_000)

    @field_validator("title", "content", mode="before")
    @classmethod
    def reject_blank_text(cls, value, info):
        if isinstance(value, str) and not value.strip():
            label = "Title" if info.field_name == "title" else "Content"
            raise ValueError(f"{label} cannot be blank.")
        return value


class ThoughtResponse(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime
    edited_at: datetime


class ErrorResponse(BaseModel):
    detail: str


class ValidationErrorResponse(BaseModel):
    detail: str
    errors: list[dict]
