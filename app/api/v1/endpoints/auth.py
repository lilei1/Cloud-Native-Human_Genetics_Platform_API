"""
Authentication endpoint for user login and management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
import structlog

from app.core.database import get_db
from app.core.config import settings
from app.core.security import create_access_token, get_current_user, verify_password
from app.models.user import User
from app.schemas.auth import Token, UserCreate, UserResponse, UserUpdate

logger = structlog.get_logger()
router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@router.post("/register", response_model=UserResponse)
async def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Register a new user."""
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already registered"
        )
    
    try:
        # Create new user
        from app.core.security import get_password_hash
        hashed_password = get_password_hash(user_data.password)
        
        user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password,
            full_name=user_data.full_name,
            organization=user_data.organization
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        logger.info("New user registered", username=user_data.username)
        return UserResponse.from_orm(user)
        
    except Exception as e:
        logger.error("Failed to register user", username=user_data.username, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to register user")

@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Login and get access token."""
    # Authenticate user
    user = db.query(User).filter(User.username == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    # Update last login
    user.update_last_login()
    db.commit()
    
    logger.info("User logged in successfully", username=user.username)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current user information."""
    return UserResponse.from_orm(current_user)

@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user information."""
    try:
        # Update allowed fields
        if user_update.full_name is not None:
            current_user.full_name = user_update.full_name
        if user_update.organization is not None:
            current_user.organization = user_update.organization
        if user_update.preferences is not None:
            current_user.set_preferences(user_update.preferences)
        
        db.commit()
        db.refresh(current_user)
        
        logger.info("User profile updated", username=current_user.username)
        return UserResponse.from_orm(current_user)
        
    except Exception as e:
        logger.error("Failed to update user profile", username=current_user.username, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update user profile")

@router.post("/me/change-password")
async def change_password(
    current_password: str,
    new_password: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change user password."""
    # Verify current password
    if not verify_password(current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect"
        )
    
    try:
        # Hash new password
        from app.core.security import get_password_hash
        new_hashed_password = get_password_hash(new_password)
        
        # Update password
        current_user.hashed_password = new_hashed_password
        db.commit()
        
        logger.info("User password changed", username=current_user.username)
        return {"message": "Password changed successfully"}
        
    except Exception as e:
        logger.error("Failed to change password", username=current_user.username, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to change password")

@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user)
):
    """Logout user (client should discard token)."""
    logger.info("User logged out", username=current_user.username)
    return {"message": "Logged out successfully"}

@router.get("/users", response_model=list[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all users (admin only)."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    
    users = db.query(User).offset(skip).limit(limit).all()
    return [UserResponse.from_orm(user) for user in users]

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a user (admin only)."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    
    if current_user.id == user_id:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete yourself"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        db.delete(user)
        db.commit()
        
        logger.info("User deleted", deleted_user_id=user_id, deleted_by=current_user.username)
        return {"message": "User deleted successfully"}
        
    except Exception as e:
        logger.error("Failed to delete user", user_id=user_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete user")

