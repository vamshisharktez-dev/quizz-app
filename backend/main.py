"""
main.py - FastAPI Application Entry Point for Quiz App.

Provides endpoints for authentication (Module 3), system health,
and configuration checks without exposing secrets.
"""

from fastapi import FastAPI, Depends, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

from config import settings
from supabase_client import get_supabase_client
from models import (
    UserRegisterRequest,
    UserLoginRequest,
    AuthResponse,
    UserProfile
)
import auth_service


app = FastAPI(
    title="Quiz App Backend API",
    description="FastAPI backend for Quiz App with secure Supabase Auth integration.",
    version="1.0.0"
)

# ==========================================
# CORS (Cross-Origin Resource Sharing) Setup
# ==========================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows frontend local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Authentication Token Helper Dependency
# ==========================================

def get_token_from_header(authorization: Optional[str] = Header(None)) -> str:
    """Extracts the Bearer token from the Authorization header."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header is required."
        )
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format. Expected 'Bearer <token>'."
        )
    return parts[1]


# ==========================================
# Health & Verification Endpoints
# ==========================================

@app.get("/", tags=["Health"])
def root():
    """Welcome and basic status check endpoint."""
    return {
        "app": "Quiz App Backend",
        "status": "online",
        "version": "1.0.0",
        "docs_url": "/docs"
    }


@app.get("/api/health", tags=["Health"])
def health_check():
    """
    Health check endpoint.
    Reports operational status and configuration state without exposing secrets.
    """
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "supabase_configured": settings.is_supabase_configured
    }


@app.get("/api/config-check", tags=["Configuration"])
def config_check():
    """
    Configuration verification endpoint.
    Verifies that backend/.env is correctly loaded and indicates whether
    the required Supabase variables are present, without exposing any secret keys.
    """
    is_configured = settings.is_supabase_configured
    has_url = bool(settings.SUPABASE_URL.strip() and "your-project-id" not in settings.SUPABASE_URL)
    has_key = bool(settings.SUPABASE_KEY.strip() and "your-supabase-key" not in settings.SUPABASE_KEY)

    if is_configured:
        client = get_supabase_client()
        client_initialized = client is not None
        message = (
            "Configuration successful! Supabase credentials are loaded and ready."
            if client_initialized
            else "Credentials found, but Supabase client failed to initialize. Please check URL/key format."
        )
    else:
        client_initialized = False
        message = (
            "Supabase credentials are NOT configured yet. "
            "Please paste your SUPABASE_URL and SUPABASE_KEY into backend/.env"
        )

    return {
        "environment": settings.ENVIRONMENT,
        "supabase_url_set": has_url,
        "supabase_key_set": has_key,
        "supabase_ready": client_initialized,
        "masked_url": settings.masked_supabase_url,
        "message": message
    }


# ==========================================
# Module 3: Authentication Endpoints
# ==========================================

@app.post(
    "/api/auth/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"]
)
def register_endpoint(payload: UserRegisterRequest):
    """
    Registers a new user account with name, email, and password.
    Creates the account securely in Supabase Auth.
    """
    return auth_service.register_user(payload)


@app.post(
    "/api/auth/login",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"]
)
def login_endpoint(payload: UserLoginRequest):
    """
    Authenticates an existing user with email and password via Supabase Auth.
    Returns session JWT access token and user profile.
    """
    return auth_service.login_user(payload)


@app.get(
    "/api/auth/me",
    response_model=UserProfile,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"]
)
def get_me_endpoint(token: str = Depends(get_token_from_header)):
    """
    Retrieves the authenticated user's profile using their Bearer token.
    Validates token validity directly with Supabase.
    """
    return auth_service.get_current_user_profile(token)


@app.post(
    "/api/auth/logout",
    status_code=status.HTTP_200_OK,
    tags=["Authentication"]
)
def logout_endpoint(authorization: Optional[str] = Header(None)):
    """
    Logs out the user session from Supabase.
    """
    token = None
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
    return auth_service.logout_user(token)
