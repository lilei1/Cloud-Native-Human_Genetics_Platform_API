"""
Pydantic schemas for authentication and user management.
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime

class UserCreate(BaseModel):
    """Schema for creating a new user."""
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password")
    full_name: Optional[str] = Field(None, max_length=100, description="Full name")
    organization: Optional[str] = Field(None, max_length=100, description="Organization")

class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    username: str
    email: str
    full_name: Optional[str]
    organization: Optional[str]
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime]
    
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    """Schema for updating user information."""
    full_name: Optional[str] = Field(None, max_length=100)
    organization: Optional[str] = Field(None, max_length=100)
    preferences: Optional[Dict[str, Any]] = None

class UserLogin(BaseModel):
    """Schema for user login."""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")

class Token(BaseModel):
    """Schema for authentication token."""
    access_token: str
    token_type: str
    expires_in: int

class TokenData(BaseModel):
    """Schema for token data."""
    username: Optional[str] = None

class PasswordChange(BaseModel):
    """Schema for password change."""
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password")

class PasswordReset(BaseModel):
    """Schema for password reset request."""
    email: EmailStr = Field(..., description="User email address")

class PasswordResetConfirm(BaseModel):
    """Schema for password reset confirmation."""
    token: str = Field(..., description="Reset token")
    new_password: str = Field(..., min_length=8, description="New password")

class UserPreferences(BaseModel):
    """Schema for user preferences."""
    theme: Optional[str] = Field("light", description="UI theme preference")
    language: Optional[str] = Field("en", description="Language preference")
    notifications: Optional[Dict[str, bool]] = Field(default_factory=dict)
    analysis_defaults: Optional[Dict[str, Any]] = Field(default_factory=dict)
    display_settings: Optional[Dict[str, Any]] = Field(default_factory=dict)

