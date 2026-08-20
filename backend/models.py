"""
models.py - Pydantic Data Models for Quiz App Authentication (Module 3).

Defines request and response schemas for user registration, login, profile inspection,
and session management with input validation.
"""

import re
from typing import Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


class UserRegisterRequest(BaseModel):
    """Schema for user account registration."""
    name: str = Field(..., min_length=2, max_length=100, description="Full name of the user")
    email: str = Field(..., description="Valid email address")
    password: str = Field(..., min_length=6, max_length=128, description="Account password (min 6 characters)")
    confirm_password: str = Field(..., description="Password confirmation")

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        name = v.strip()
        if len(name) < 2:
            raise ValueError("Name must be at least 2 characters long.")
        return name

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        email = v.strip().lower()
        # Basic regex validation for standard email format
        email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
        if not re.match(email_pattern, email):
            raise ValueError("Please provide a valid email address.")
        return email

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long.")
        return v

    @model_validator(mode="after")
    def check_passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class UserLoginRequest(BaseModel):
    """Schema for user authentication credentials."""
    email: str = Field(..., description="Registered email address")
    password: str = Field(..., description="Account password")

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class UserProfile(BaseModel):
    """User profile information safe for public client exposure."""
    id: str
    email: str
    full_name: Optional[str] = None
    created_at: Optional[str] = None
    role: Optional[str] = "authenticated"


class AuthResponse(BaseModel):
    """Standardized authentication response payload."""
    success: bool
    message: str
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_type: Optional[str] = "bearer"
    user: Optional[UserProfile] = None
    requires_email_confirmation: bool = False
