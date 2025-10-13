import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# Configure logging
logger = logging.getLogger(__name__)

from pydantic import BaseModel

from src.models.models import User
from src.schemas.db_schemas import UserOut
from src.services.db_connection import AsyncSessionLocal


# Schemas for authentication
class LoginRequest(BaseModel):
    """Class LoginRequest."""
    username: str
    password: str

class Token(BaseModel):
    """Class Token."""
    access_token: str
    token_type: str
    user: UserOut

from dotenv import load_dotenv

from src.config import settings

load_dotenv()

# Security configuration - Use settings instead of os.getenv
SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter()

# Dependency to get DB session
async def get_db():
    """Function get_db."""
    async with AsyncSessionLocal() as session:
        yield session

def verify_password(plain_password, hashed_password):
    """Function verify_password."""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    """Function get_password_hash."""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Function create_access_token."""
    try:
        # Validate SECRET_KEY
        if not SECRET_KEY:
            raise ValueError("SECRET_KEY is not configured")
            
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now() + expires_delta
        else:
            expire = datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    except (TypeError, ValueError) as e:
        # Log the error and raise a more specific exception
        print(f"Error creating JWT token: {str(e)}")
        raise ValueError(f"Failed to create access token: {str(e)}")

# Use the same path as defined in the router
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    """Function get_current_user."""
    try:
        # Validate SECRET_KEY is available
        if not SECRET_KEY:
            logger.error("SECRET_KEY is not configured")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authentication system misconfigured"
            )
            
        # Decode token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token inválido")            
            
    except JWTError as e:
        # Log the specific JWT error
        print(f"JWT Error: {str(e)}")
        raise HTTPException(status_code=401, detail="Token inválido o expirado")
    
    try:
        # Buscar usuario
        result = await db.execute(
            select(User).where(User.username == username)
        )
        user = result.scalar_one_or_none()
        
        if user is None:
            raise HTTPException(status_code=401, detail="Usuario no encontrado")
        
        return user
    except Exception as e:
        # Log database errors
        print(f"Database error in get_current_user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving user information"
        )

# También en auth_route.py o en un archivo separado:
async def require_admin(current_user: User = Depends(get_current_user)):
    """Function require_admin."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="No tienes permisos de administrador")
    return current_user

@router.post("/auth/token", response_model=Token)
async def login(login_data: OAuth2PasswordRequestForm=Depends(), db: AsyncSession = Depends(get_db)):
    """Function login."""
    try:
        # Validate input
        if not login_data.username or not login_data.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username and password are required",
            )
            
        # Query user by username
        result = await db.execute(
            select(User).where(User.username == login_data.username)
        )
        user = result.scalar_one_or_none()
        
        if not user or not verify_password(login_data.password, user.hashed_password):
            # Log failed login attempt (in production, use proper logging)
            logger.info(f"Failed login attempt for username: {login_data.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create access token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username, "user_id": user.id},
            expires_delta=access_token_expires
        )
        
        # Convert SQLAlchemy model to Pydantic model
        user_out = UserOut(
            id=user.id,
            username=user.username,
            email=user.email,
            role=user.role
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user_out
        }
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except ValueError as e:
        # Handle errors from create_access_token
        logger.error(f"Token creation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Authentication system error"
        )
    except Exception as e:
        # Log the error (in production, use proper logging)
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during authentication",
        )
