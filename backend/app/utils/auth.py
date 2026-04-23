from datetime import datetime, timedelta
from typing import Optional
import hashlib
import bcrypt
from jose import JWTError, jwt
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = "your-secret-key-change-in-production-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

settings = Settings()

BCRYPT_ROUNDS = 12

def _hash_password_sha256(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def _ensure_utf8_bytes(s: str) -> bytes:
    return s.encode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        sha256_password = _hash_password_sha256(plain_password)
        password_bytes = _ensure_utf8_bytes(sha256_password)
        hashed_bytes = _ensure_utf8_bytes(hashed_password)
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        try:
            password_bytes = _ensure_utf8_bytes(plain_password)
            if len(password_bytes) > 72:
                password_bytes = password_bytes[:72]
            hashed_bytes = _ensure_utf8_bytes(hashed_password)
            return bcrypt.checkpw(password_bytes, hashed_bytes)
        except Exception:
            return False

def get_password_hash(password: str) -> str:
    sha256_password = _hash_password_sha256(password)
    password_bytes = _ensure_utf8_bytes(sha256_password)
    salt = bcrypt.gensalt(rounds=BCRYPT_ROUNDS)
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
