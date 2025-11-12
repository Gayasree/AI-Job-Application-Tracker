import bcrypt
import jwt
import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from flask import request

# Load environment variables
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "your-default-secret")  # Use a strong secret in production

# ---------------------------
# Password Hashing Utilities
# ---------------------------
def hash_password(password: str) -> str:
    """Hash a plain-text password."""
    try:
        if not isinstance(password, str) or len(password) < 1:
            raise ValueError("Password must be a non-empty string")
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    except Exception as e:
        raise ValueError(f"Password hashing failed: {str(e)}")

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against a hashed value."""
    try:
        if not isinstance(password, str) or not isinstance(hashed, str):
            return False
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except Exception:
        return False

# ---------------------------
# JWT Token Utilities
# ---------------------------
def create_access_token(data: dict, expires_minutes: int = 60) -> str:
    """Create a JWT token with expiration."""
    try:
        if not isinstance(data, dict):
            raise ValueError("Data must be a dictionary")
        if not isinstance(expires_minutes, int) or expires_minutes <= 0:
            expires_minutes = 60
        
        payload = data.copy()
        payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
        return jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    except Exception as e:
        raise ValueError(f"Token creation failed: {str(e)}")

def decode_access_token(token: str) -> dict | None:
    """Decode a JWT token and return its payload, or None if invalid/expired."""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

# ---------------------------
# Flask Helper
# ---------------------------
def get_current_user() -> dict | None:
    """
    Get the current logged-in user from the Authorization header.
    Returns payload if valid, otherwise None.
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    token = parts[1]
    return decode_access_token(token)
