from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from pydantic_settings import BaseSettings
from models.user import User
from models.problem import Problem
from models.answer import Answer
from models.resource import Resource
from models.question import Question


class Settings(BaseSettings):
   
 
    MONGO_URL: str
    DB_NAME: str
    
   
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

   
    GEMINI_API_KEY: str

    class Config:
        env_file = ".env"


settings = Settings()


client = AsyncIOMotorClient(settings.MONGO_URL)
db = client[settings.DB_NAME]


async def init_db():
    """
    Initializes Beanie with the database client and all document models.
    This should be called during the FastAPI startup event.
    """
    await init_beanie(
        database=db,
        document_models=[
            User,
            Problem,
            Answer,
            Resource,
            Question
        ]
    )