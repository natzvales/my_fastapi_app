from passlib.context import CryptContext

import secrets
import hashlib
from datetime import datetime, timedelta


pwd_context = CryptContext(schemes=["argon2"])

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)

# 1. Generate a secure, URL-safe token to send to the user
def generate_reset_token() -> str:
    return secrets.token_urlsafe(32)

# 2. Hash the token before saving it to the DB
def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()