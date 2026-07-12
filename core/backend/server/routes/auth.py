"""Toolkit Backend Routes - Auth (Supabase)."""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, EmailStr

from server.settings.config import SUPABASE_URL, SUPABASE_KEY

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _get_client():
    """Lazy-init a Supabase client (publishable key = anon)."""
    from supabase import create_client
    return create_client(SUPABASE_URL, SUPABASE_KEY)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    name: str


class SessionRequest(BaseModel):
    access_token: str


class RefreshRequest(BaseModel):
    refresh_token: str


@router.post("/login")
async def login(request: LoginRequest):
    """Sign in with email and password via Supabase Auth."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(status_code=500, detail="Supabase not configured")

    client = _get_client()
    try:
        result = client.auth.sign_in_with_password(
            {"email": request.email, "password": request.password}
        )
        return {
            "ok": True,
            "message": "Login authorized",
            "access_token": result.session.access_token,
            "refresh_token": result.session.refresh_token,
            "expires_at": result.session.expires_at,
            "user": {
                "id": result.user.id,
                "email": result.user.email,
                "name": result.user.user_metadata.get("name", ""),
            },
        }
    except Exception as exc:
        error_msg = "Invalid credentials"
        if "Invalid login credentials" in str(exc):
            error_msg = "Invalid login credentials"
        elif "Email not confirmed" in str(exc):
            error_msg = "Email not confirmed"
        raise HTTPException(status_code=401, detail=error_msg)


@router.post("/signup")
async def signup(request: SignupRequest):
    """Create a new account via Supabase Auth."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(status_code=500, detail="Supabase not configured")

    client = _get_client()
    try:
        result = client.auth.sign_up(
            {
                "email": request.email,
                "password": request.password,
                "options": {
                    "data": {"name": request.name},
                },
            }
        )
        return {
            "ok": True,
            "message": "Account created",
            "access_token": result.session.access_token if result.session else None,
            "refresh_token": result.session.refresh_token if result.session else None,
            "user": {
                "id": result.user.id,
                "email": result.user.email,
                "name": result.user.user_metadata.get("name", ""),
            } if result.user else None,
            "confirmation_required": result.session is None,
        }
    except Exception as exc:
        error_msg = "Could not create account"
        if "already registered" in str(exc).lower():
            error_msg = "Email already registered"
        raise HTTPException(status_code=400, detail=error_msg)


@router.post("/session")
async def get_session(request: SessionRequest):
    """Verify an access token and return the current session."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(status_code=500, detail="Supabase not configured")

    client = _get_client()
    try:
        result = client.auth.get_user(request.access_token)
        if not result or not result.user:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {
            "ok": True,
            "user": {
                "id": result.user.id,
                "email": result.user.email,
                "name": result.user.user_metadata.get("name", ""),
            },
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.post("/refresh")
async def refresh_session(request: RefreshRequest):
    """Refresh an expired access token."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(status_code=500, detail="Supabase not configured")

    client = _get_client()
    try:
        result = client.auth.refresh_session(request.refresh_token)
        if not result or not result.session:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        return {
            "ok": True,
            "access_token": result.session.access_token,
            "refresh_token": result.session.refresh_token,
            "expires_at": result.session.expires_at,
            "user": {
                "id": result.user.id,
                "email": result.user.email,
                "name": result.user.user_metadata.get("name", ""),
            } if result.user else None,
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")


@router.post("/logout")
async def logout(request: SessionRequest):
    """Sign out via Supabase Auth."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        return {"ok": True, "message": "No Supabase configured"}

    client = _get_client()
    try:
        client.auth.sign_out(request.access_token)
    except Exception:
        pass
    return {"ok": True, "message": "Logged out"}
