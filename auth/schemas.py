from uuid import UUID
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator


class RegisterUser(BaseModel):
    email: EmailStr
    password: str
    full_name: str

    @field_validator('email', 'password', 'full_name', mode='before')
    def require_field(cls, v, info):
        if v is None:
            raise ValueError(f"{info.field_name} is required")
        return v

class LoginUser(BaseModel):
    email: EmailStr
    password: str

    @field_validator('email', 'password', mode='before')
    def require_field(cls, v, info):
        if v is None:
            raise ValueError(f"{info.field_name} is required")
        return v
    
class ForgotPasswordRequest(BaseModel):
    email: EmailStr

    @field_validator('email', mode='before')
    def require_field(cls, v):
        if v is None:
            raise ValueError("email is required")
        return v
    
class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

    @field_validator('token', 'new_password', mode='before')
    def require_field(cls, v, info):
        if v is None:
            raise ValueError(f"{info.field_name} is required")
        return v
    
class CreateNewPasswordRequest(BaseModel):
    new_password: Optional[str] = None

    @field_validator('new_password', mode='before')
    def require_field(cls, v):
        if v is None:
            raise ValueError("new_password is required")
        return v

class Token(BaseModel):
    email: EmailStr
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: UUID
    email: EmailStr
    role: str
    is_verified: bool