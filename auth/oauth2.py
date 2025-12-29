from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, OAuth2PasswordBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from startups.config import settings


security = HTTPBearer()


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)


def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_REFRESH_SECRET, algorithm=settings.ALGORITHM)


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token and return the payload"""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM])
        print(payload)
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

# async def get_current_user():
#     # """Dependency to get the current user from the token payload"""
#     # user_id = payload.get("sub")
#     # if user_id is None:
#     #     raise HTTPException(
#     #         status_code=status.HTTP_401_UNAUTHORIZED,
#     #         detail="Invalid token payload",
#     #         headers={"WWW-Authenticate": "Bearer"},
#     #     )
#     # return {"user_id": user_id, "role": payload.get("role")}


def require_admin(payload: dict = Depends(verify_token)):
    """Dependency to ensure the user has admin role"""
    role = payload.get("role")
    if role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can perform this action"
        )
    return payload


def require_role(role: str):
    """Decorator factory that can be used as a dependency decorator on path operations.

    Usage:
        @router.post("/something")
        @require_role('admin')
        def endpoint(...):
            ...

    This implements the role check as a FastAPI dependency by injecting a hidden
    parameter into the wrapped function's signature so FastAPI will execute it.
    """
    def role_dependency(payload: dict = Depends(verify_token)):
        user_role = payload.get("role")
        if user_role != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires role: {role}"
            )
        return payload

    def decorator(func):
        from functools import wraps
        import inspect
        from fastapi import Depends

        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        # Create a new signature that appends a hidden dependency parameter
        sig = inspect.signature(func)
        param_name = f"_require_role_{role}"
        # ensure unique param name
        i = 1
        base = param_name
        while param_name in sig.parameters:
            param_name = f"{base}_{i}"
            i += 1

        new_param = inspect.Parameter(
            param_name,
            kind=inspect.Parameter.KEYWORD_ONLY,
            default=Depends(role_dependency),
        )

        params = list(sig.parameters.values()) + [new_param]
        wrapper.__signature__ = sig.replace(parameters=params)
        return wrapper

    return decorator