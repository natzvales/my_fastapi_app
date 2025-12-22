import uuid
from sqlalchemy import Column, UUID, DateTime, String, Boolean
from sqlalchemy.sql import func
from startups.database import Base


class Job(Base):
    __tablename__ = "jobs"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String)
    result_path = Column(String, nullable=True)