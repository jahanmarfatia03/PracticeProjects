from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional

class TodoCreate(BaseModel):
    title: str = Field(..., example="Buy groceries")
    completed: bool = Field(default=False, example=False)

class Todo(BaseModel):
    id: UUID = Field(..., example="550e8400-e29b-41d4-a716-446655440000")
    title: str = Field(..., example="Buy groceries")
    completed: bool = Field(..., example=False)

    class Config:
        from_attributes = True

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, example="Buy groceries")
    completed: Optional[bool] = Field(None, example=True)
