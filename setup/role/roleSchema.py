import uuid
from sqlalchemy import Column, UUID, DateTime, String, Boolean
from sqlalchemy.sql import func
from startups.database import Base


class JobStatus(Base):
    __tablename__ = "job_status"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name_of_role = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)