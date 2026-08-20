"""
auth_service.py - Authentication Service for Supabase Auth Integration.

Handles user signup, login, session validation, and logout using the official
Supabase Python Client. Translates Supabase exceptions into clean, user-friendly
HTTP exceptions.
"""

from typing import Optional
from fastapi import HTTPException, status
from models import UserRegisterRequest, UserLoginRequest, AuthResponse, UserProfile
from supabase_client import get_supabase_client


def get_client_or_raise():
    """Helper to verify that Supabase is properly configured."""
    client = get_supabase_client()
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase authentication is not configured. Please check backend/.env settings."
        )
    return client


def register_user(req: UserRegisterRequest) -> AuthResponse:
    """
    Registers a new user account in Supabase Auth.
    Attaches full_name in user metadata.
    """
    client = get_client_or_raise()

    try:
        response = client.auth.sign_up({
            "email": req.email,
            "password": req.password,
            "options": {
                "data": {
                    "full_name": req.name
                }
            }
        })

        user_data = response.user
        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create user account. Please try again."
            )

        full_name = ""
        if user_data.user_metadata:
            full_name = user_data.user_metadata.get("full_name", req.name)

        profile = UserProfile(
            id=str(user_data.id),
            email=str(user_data.email),
            full_name=full_name,
            created_at=str(user_data.created_at) if hasattr(user_data, "created_at") else None,
            role=str(user_data.role) if hasattr(user_data, "role") and user_data.role else "authenticated"
        )

        has_session = response.session is not None
        access_token = response.session.access_token if has_session else None
        refresh_token = response.session.refresh_token if has_session else None

        if has_session:
            message = "Registration successful! You are now logged in."
            requires_confirmation = False
        else:
            message = "Account registered successfully! If email confirmation is enabled in your Supabase project, please check your inbox before logging in."
            requires_confirmation = True

        return AuthResponse(
            success=True,
            message=message,
            access_token=access_token,
            refresh_token=refresh_token,
            user=profile,
            requires_email_confirmation=requires_confirmation
        )

    except HTTPException:
        raise
    except Exception as e:
        err_msg = str(e)
        err_lower = err_msg.lower()
        if "rate limit" in err_lower:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Supabase email rate limit reached (too many confirmation emails requested). To allow unlimited instant signups, turn off 'Confirm email' in your Supabase Dashboard -> Authentication -> Providers -> Email."
            )
        elif "already registered" in err_lower or "user already exists" in err_lower:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this email address already exists. Please log in instead."
            )
        elif "password" in err_lower and "least 6" in err_lower:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 6 characters long."
            )
        elif "invalid" in err_lower and "email" in err_lower:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The provided email address is invalid or not accepted by Supabase."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Registration failed: {err_msg}"
            )


def login_user(req: UserLoginRequest) -> AuthResponse:
    """
    Authenticates a user with email and password via Supabase Auth.
    Returns access token, refresh token, and user profile upon success.
    """
    client = get_client_or_raise()

    try:
        response = client.auth.sign_in_with_password({
            "email": req.email,
            "password": req.password
        })

        if not response.user or not response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid login credentials."
            )

        full_name = ""
        if response.user.user_metadata:
            full_name = response.user.user_metadata.get("full_name", "")

        profile = UserProfile(
            id=str(response.user.id),
            email=str(response.user.email),
            full_name=full_name,
            created_at=str(response.user.created_at) if hasattr(response.user, "created_at") else None,
            role=str(response.user.role) if hasattr(response.user, "role") and response.user.role else "authenticated"
        )

        return AuthResponse(
            success=True,
            message="Login successful!",
            access_token=response.session.access_token,
            refresh_token=response.session.refresh_token,
            user=profile,
            requires_email_confirmation=False
        )

    except HTTPException:
        raise
    except Exception as e:
        err_msg = str(e)
        if "invalid login credentials" in err_msg.lower() or "invalid credentials" in err_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password. Please try again."
            )
        elif "email not confirmed" in err_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your email address has not been confirmed yet. Please check your inbox for the confirmation link (or disable email confirmation in your Supabase Auth settings)."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Login failed: {err_msg}"
            )


def get_current_user_profile(token: str) -> UserProfile:
    """
    Validates a JWT session token with Supabase and retrieves the user profile.
    """
    client = get_client_or_raise()

    try:
        user_res = client.auth.get_user(token)
        if not user_res or not user_res.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired session. Please log in again."
            )

        user = user_res.user
        full_name = ""
        if user.user_metadata:
            full_name = user.user_metadata.get("full_name", "")

        return UserProfile(
            id=str(user.id),
            email=str(user.email),
            full_name=full_name,
            created_at=str(user.created_at) if hasattr(user, "created_at") else None,
            role=str(user.role) if hasattr(user, "role") and user.role else "authenticated"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {str(e)}"
        )


def logout_user(token: Optional[str] = None) -> dict:
    """
    Signs out the user session from Supabase.
    """
    client = get_client_or_raise()
    try:
        if token:
            client.auth.sign_out(token)
        return {"success": True, "message": "Successfully logged out."}
    except Exception:
        # Sign out should succeed gracefully even if token was already expired
        return {"success": True, "message": "Logged out successfully."}
