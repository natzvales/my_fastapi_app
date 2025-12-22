from uuid import UUID
from typing import Optional, ClassVar
from pydantic import BaseModel, field_validator, ValidationError
from datetime import datetime


class JobFileValidation(BaseModel):
    """Validation schema for job file uploads"""
    
    filename: str
    file_size: int
    
    # Valid file extensions
    ALLOWED_EXTENSIONS: ClassVar[set[str]] = {".ifc", ".dxf"}
    MAX_FILE_SIZE: ClassVar[int] = 200 * 1024 * 1024  # 200 MB
    MIN_FILE_SIZE: ClassVar[int] = 1024  # 1 KB
    
    @field_validator('filename')
    @classmethod
    def validate_filename(cls, v: str) -> str:
        """Validate filename format and extension"""
        if not v or not isinstance(v, str):
            raise ValueError("Filename must be a non-empty string")
        
        # Check if filename has extension
        if '.' not in v:
            raise ValueError("File must have a valid extension (.ifc or .dxf)")
        
        # Get file extension
        ext = v[v.rfind('.'):].lower()
        if ext not in cls.ALLOWED_EXTENSIONS:
            raise ValueError(f"Invalid file format. Allowed formats: {', '.join(cls.ALLOWED_EXTENSIONS)}")
        
        # Check filename length
        if len(v) > 255:
            raise ValueError("Filename is too long (max 255 characters)")
        
        return v
    
    @field_validator('file_size')
    @classmethod
    def validate_file_size(cls, v: int) -> int:
        """Validate file size is within acceptable range"""
        # if v < cls.MIN_FILE_SIZE:
        #     raise ValueError(f"File is too small (minimum {cls.MIN_FILE_SIZE} bytes)")
        
        if v > cls.MAX_FILE_SIZE:
            raise ValueError(f"File is too large (maximum {cls.MAX_FILE_SIZE / (1024*1024):.0f} MB)")
        
        return v


class JobCreated(BaseModel):
    """Schema for job creation response"""
    # model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    status: str
    created_at: datetime
    file: str
    detail: Optional[str] = None
    
    class Config:
        from_attributes = True


class JobResponse(BaseModel):
    """Schema for job response"""
    
    id: UUID
    status: str
    created_at: datetime
    file: str
    result_path: Optional[str] = None
    
    class Config:
        from_attributes = True

class JobResponseList(BaseModel):
    """Schema for job response"""
    
    id: UUID
    status: str
    created_at: datetime
    file: str
    
    class Config:
        from_attributes = True


class JobStatusUpdate(BaseModel):
    """Schema for updating job status"""
    
    status: str
    detail: Optional[str] = None