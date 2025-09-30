from beanie import Document
from pydantic import Field
from typing import Optional
from datetime import datetime

class Answer(Document):
    content: str = Field(..., min_length=1)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    question_id: str = Field(...)  # store Question id as string
    user_id: Optional[str] = None  # user id from JWT

    class Settings:
        name = "answers"  
