import os
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from jose import JWTError, jwt
from dotenv import load_dotenv


load_dotenv()



SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM")

if not SECRET_KEY or not ALGORITHM:
    raise RuntimeError("JWT_SECRET_KEY and JWT_ALGORITHM must be set in the environment or a .env file.")


oauth2_scheme = HTTPBearer()


async def verify_jwt(token: HTTPBearer = Depends(oauth2_scheme)) -> str:
    """
    Verifies the JWT token from the Authorization header and returns the user ID.

    This function is a FastAPI dependency, designed to be used in your path operations
    to protect routes and identify the current user.

    Raises:
        HTTPException(401): If the token is invalid, expired, malformed, or missing.
    
    Returns:
        str: The user ID extracted from the token's payload.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:

        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        
   
        user_id: str = payload.get("sub") 
        
        if user_id is None:
            raise credentials_exception
            
    except JWTError:
        raise credentials_exception
        
    return user_id