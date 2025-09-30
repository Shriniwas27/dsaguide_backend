from beanie import Document
from pydantic import EmailStr, Field
from uuid import UUID, uuid4

class User(Document):
   
    user_id: UUID = Field(default_factory=uuid4, unique=True)
    name: str
    email: EmailStr
    hash_password: str

    class Settings:
        name = "users"
