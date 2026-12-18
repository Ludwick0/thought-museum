from pydantic import BaseModel


class ThoughtInput(BaseModel):
    title: str
    content: str


class ThoughtResponse(BaseModel):
    id: int
    title: str
    content: str
    created_at: str
    edited_at: str
