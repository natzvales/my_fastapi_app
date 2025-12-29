from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from auth.schemas import UserOut
from startups.config import settings
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from startups.database import get_db
from auth import models as auth_models
from uuid import UUID as UUID_cls

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_db)) -> UserOut:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"},
            )

        try:
            user_uuid = UUID_cls(user_id)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid user id in token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = db.query(auth_models.User).filter(auth_models.User.id == user_uuid).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return UserOut(id=user.id, email=user.email, role=user.role, is_verified=user.is_verified)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

