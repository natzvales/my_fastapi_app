import uuid
from enum import Enum
from sqlalchemy import Column, UUID, DateTime, String, Boolean
from sqlalchemy.sql import func
from startups.database import Base

class JobStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class Job(Base):
    __tablename__ = "jobs"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    input_file_path = Column(String, nullable=False)
    output_file_path = Column(String, nullable=True)
    result_file_path = Column(String, nullable=True)

    status = Column(String, nullable=False, default=JobStatus.PENDING.value)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    