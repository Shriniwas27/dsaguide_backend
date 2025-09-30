from beanie import Document
from pydantic import Field
from typing import Optional
from datetime import datetime

class Question(Document):
    title: str = Field(..., min_length=1, max_length=200)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user_id: Optional[str] = None 

    class Settings:
        name = "questions" 
