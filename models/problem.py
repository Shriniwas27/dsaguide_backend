from beanie import Document
from pydantic import Field
from typing import Optional
from datetime import datetime

class Problem(Document):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user_id: Optional[str] = None  # store user ID as string from JWT
    difficulty: Optional[str] = None
    topic: Optional[str] = None
    platform: Optional[str] = None

    class Settings:
        name = "problems" 
