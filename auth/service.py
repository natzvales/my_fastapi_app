from datetime import datetime
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from auth import schemas, utils, oauth2, models as auth_models
from startups.config import settings
from startups.database import get_db
from fastapi import HTTPException, Depends
import asyncio


async def register_user(user_data: schemas.RegisterUser, db: Session = Depends(get_db)):
    """Register a new user with email and password (async wrapper)."""
    def _register():
        user = db.query(auth_models.User).filter(auth_models.User.email == user_data.email).first()
        if user:
            raise HTTPException(status_code=400, detail="Email already registered")

        hashed = utils.hash_password(user_data.password)
        new_user = auth_models.User(email=user_data.email, hashed_password=hashed)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user

    return await asyncio.to_thread(_register)


async def login_user(credentials: schemas.LoginUser, db: Session = Depends(get_db)):
    """Authenticate user and return tokens (async wrapper)."""
    def _login():
        user = db.query(auth_models.User).filter(auth_models.User.email == credentials.email).first()
        if not user or not utils.verify_password(credentials.password, user.hashed_password):
            raise HTTPException(status_code=400, detail="Invalid credentials")

        access = oauth2.create_access_token({"sub": str(user.id), "role": user.role})
        refresh = oauth2.create_refresh_token({"sub": str(user.id)})

        return {"email": user.email, "access_token": access, "refresh_token": refresh}

    return await asyncio.to_thread(_login)

async def get_current_user(payload: dict):
    """Retrieve current user details from token payload."""
    user_id = payload.get("sub")
    def _get_user():
        user = db.query(auth_models.User).filter(auth_models.User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    return await asyncio.to_thread(_get_user)

async def refresh_access_token(refresh_token: str):
    """Generate new access token using refresh token."""
    try:
        payload = jwt.decode(refresh_token, settings.JWT_REFRESH_SECRET, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=403, detail="Invalid refresh token")

    access = oauth2.create_access_token({"sub": user_id})
    new_refresh = oauth2.create_refresh_token({"sub": user_id})

    return {"access_token": access, "refresh_token": new_refresh}

async def initiate_password_reset(email_request: schemas.ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Initiate password reset process by generating and storing a reset token."""
    def _initiate():
        user = db.query(auth_models.User).filter(auth_models.User.email == email_request.email).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        token = utils.generate_reset_token()
        token_hash = utils.hash_token(token)

        reset_entry = auth_models.PasswordReset(
            user_id=user.id,
            token_hash=token_hash
        )
        db.add(reset_entry)
        db.commit()

        return token  # This token should be emailed to the user in a real application

    return await asyncio.to_thread(_initiate)

async def verify_reset_token(token: str, db: Session):
    """Verify the validity of a password reset token."""
    is_valid = await asyncio.to_thread(_verify, token, db)
    return {"valid": is_valid}

async def reset_password(request: schemas.ResetPasswordRequest, db: Session = Depends(get_db)):
    """Reset user's password using a valid reset token."""
    def _reset():
        reset_entry = _verify(request.token, db)

        user = db.query(auth_models.User).filter(auth_models.User.id == reset_entry.user_id).first()
        if user:
            user.hashed_password = utils.hash_password(request.new_password)
            db.delete(reset_entry)  # Invalidate the used token
            db.commit()

        return {"message": "Password has been reset successfully"}

    return await asyncio.to_thread(_reset)


def _verify(token: str, db: Session):
        token_hash = utils.hash_token(token)
        reset_entry = db.query(auth_models.PasswordReset).filter(
            auth_models.PasswordReset.token_hash == token_hash,
            auth_models.PasswordReset.expires_at > datetime.now()
        ).first()

        if not reset_entry:
            raise HTTPException(status_code=400, detail="Invalid or expired token")

        return reset_entry