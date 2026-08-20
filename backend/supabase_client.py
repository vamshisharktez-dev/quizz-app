"""
supabase_client.py - Secure Supabase client initialization.

Initializes the Supabase client using settings loaded from environment variables.
Never hardcodes keys or URLs. Returns None if credentials are missing or unconfigured.
"""

from typing import Optional
from supabase import create_client, Client
from config import settings

_supabase_client: Optional[Client] = None


def get_supabase_client() -> Optional[Client]:
    """
    Returns an initialized Supabase client if valid credentials exist in .env.
    Returns None if credentials are not configured yet.
    """
    global _supabase_client
    if _supabase_client is not None:
        return _supabase_client

    if not settings.is_supabase_configured:
        return None

    try:
        _supabase_client = create_client(
            supabase_url=settings.SUPABASE_URL.strip(),
            supabase_key=settings.SUPABASE_KEY.strip()
        )
        return _supabase_client
    except Exception as e:
        print(f"[ERROR] Failed to initialize Supabase client: {e}")
        return None
