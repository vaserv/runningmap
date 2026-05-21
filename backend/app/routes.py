"""FastAPI authentication routes."""
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends, Header

from app.database import get_db_session, get_user_repository, User
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_token,
    extract_token_from_header,
    AuthCredentials,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(credentials: AuthCredentials):
    """Register a new user."""
    session = get_db_session()
    try:
        repo = get_user_repository(session)

        # Check if user already exists
        existing_user = repo.get_by_email(credentials.email)
        if existing_user:
            raise HTTPException(status_code=409, detail="Email already registered")

        # Create new user
        password_hash = hash_password(credentials.password)
        user = repo.create(email=credentials.email, password_hash=password_hash)

        # Generate token
        token = create_access_token(user.id, user.email)

        return TokenResponse(
            access_token=token,
            user=UserResponse(id=user.id, email=user.email, is_active=user.is_active),
        )
    finally:
        session.close()


@router.post("/login", response_model=TokenResponse)
async def login(credentials: AuthCredentials):
    """Authenticate user and return JWT token."""
    session = get_db_session()
    try:
        repo = get_user_repository(session)

        # Find user
        user = repo.get_by_email(credentials.email)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        # Verify password
        if not verify_password(credentials.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        # Check if user is active
        if not user.is_active:
            raise HTTPException(status_code=403, detail="User account is inactive")

        # Generate token
        token = create_access_token(user.id, user.email)

        return TokenResponse(
            access_token=token,
            user=UserResponse(id=user.id, email=user.email, is_active=user.is_active),
        )
    finally:
        session.close()


@router.get("/me", response_model=UserResponse)
async def get_current_user(authorization: Optional[str] = Header(None)):
    """Get current authenticated user (verify token and return user info)."""
    # Extract token from header
    token = extract_token_from_header(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")

    # Verify token
    token_data = verify_token(token)
    if not token_data:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    # Get user from database
    session = get_db_session()
    try:
        repo = get_user_repository(session)
        user = repo.get_by_id(token_data.user_id)

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if not user.is_active:
            raise HTTPException(status_code=403, detail="User account is inactive")

        return UserResponse(id=user.id, email=user.email, is_active=user.is_active)
    finally:
        session.close()
