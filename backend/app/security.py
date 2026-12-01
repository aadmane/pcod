import hashlib
import hmac
import secrets
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import AuditLog, User

bearer_scheme = HTTPBearer(auto_error=False)
token_serializer = URLSafeTimedSerializer(settings.SECRET_KEY, salt="pcos-care-auth")
reset_serializer = URLSafeTimedSerializer(settings.SECRET_KEY, salt="pcos-care-reset")


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt.encode("utf-8"), n=16384, r=8, p=1)
    return f"scrypt${salt}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, salt, expected_hex = stored_hash.split("$", 2)
        if scheme != "scrypt":
            return False
        derived = hashlib.scrypt(password.encode("utf-8"), salt=salt.encode("utf-8"), n=16384, r=8, p=1)
        return hmac.compare_digest(derived.hex(), expected_hex)
    except Exception:
        return False


def create_access_token(user_id: int, role: str) -> str:
    return token_serializer.dumps({"sub": user_id, "role": role})


def decode_access_token(token: str) -> dict:
    try:
        return token_serializer.loads(token, max_age=settings.TOKEN_EXPIRY_SECONDS)
    except SignatureExpired:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired. Please sign in again.")
    except BadSignature:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication token.")


def create_reset_token(email: str) -> str:
    return reset_serializer.dumps({"email": email})


def verify_reset_token(token: str) -> str:
    try:
        data = reset_serializer.loads(token, max_age=settings.RESET_TOKEN_EXPIRY_SECONDS)
        return data["email"]
    except (SignatureExpired, BadSignature, KeyError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token.")


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials or not credentials.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    payload = decode_access_token(credentials.credentials)
    user = db.query(User).filter(User.id == payload.get("sub")).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User account not found.")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Administrator access required.")
    return user


def log_audit(db: Session, user_id: Optional[int], action: str, resource_type: str = "", resource_id: str = "") -> None:
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id else "",
    )
    db.add(entry)
    db.commit()

