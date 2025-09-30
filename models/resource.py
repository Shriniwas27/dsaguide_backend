from beanie import Document, Indexed
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class ResourceURL(BaseModel):
    url: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)

class Resource(Document):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    resource_urls: Optional[List[ResourceURL]] = []
    
    class Settings:
        name = "resources"  
