import os
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, EmailStr, Field
from passlib.context import CryptContext
from models.user import User  
from utils.jwt_util import verify_jwt 
from jose import jwt
from dotenv import load_dotenv


load_dotenv()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

if not SECRET_KEY or not ALGORITHM:
    raise RuntimeError("JWT settings must be configured in the environment or a .env file.")


def create_access_token(data: dict) -> str:
    """Creates a new JWT access token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt



class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserPublic(BaseModel):
    id: str
    name: str
    email: EmailStr

class TokenResponse(BaseModel):
    token: str
    token_type: str = "bearer"
    user: UserPublic


auth_router = APIRouter(prefix="/auth", tags=["Authentication"])

# --- Register Route ---
@auth_router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate):
    existing_user = await User.find_one(User.email == user.email)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    hashed_password = pwd_context.hash(user.password)
    user_doc = User(
        name=user.name,
        email=user.email,
        hash_password=hashed_password
    )
    await user_doc.insert()

  
    access_token = create_access_token(data={"sub": str(user_doc.id)})
    
    return TokenResponse(
        token=access_token,
        user=UserPublic(id=str(user_doc.id), name=user_doc.name, email=user_doc.email)
    )

# --- Signin Route ---
@auth_router.post("/signin", response_model=TokenResponse)
async def signin(user: UserLogin):
    db_user = await User.find_one(User.email == user.email)
    if not db_user or not pwd_context.verify(user.password, db_user.hash_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    access_token = create_access_token(data={"sub": str(db_user.id)})
    
    return TokenResponse(
        token=access_token,
        user=UserPublic(id=str(db_user.id), name=db_user.name, email=db_user.email)
    )

# --- Get Current Logged-in User Route ---
@auth_router.get("/me", response_model=UserPublic)
async def me(current_user_id: str = Depends(verify_jwt)):

    user = await User.get(current_user_id)
    if not user:

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
    return UserPublic(id=str(user.id), name=user.name, email=user.email)