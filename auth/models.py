import uuid
from sqlalchemy import Column, UUID, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta
from startups.database import Base


class User(Base):
    __tablename__ = "users"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="user")
    is_verified = Column(Boolean, default=False)

    reset_tokens = relationship("PasswordReset", back_populates="user", cascade="all, delete-orphan")

# Separate Password Reset Model
class PasswordReset(Base):
    __tablename__ = "password_resets"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token_hash = Column(String, index=True) # Hashed version of the token
    expires_at = Column(DateTime, default=lambda: datetime.now() + timedelta(hours=1))
    
    user = relationship("User", back_populates="reset_tokens")