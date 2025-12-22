import uuid
import shutil

from pathlib import Path
from fastapi import UploadFile, File, HTTPException, Depends
from files.parsers.dxf_parser import parse_dxf_to_internal
from files.parsers.ifc_parser import parse_ifc_to_internal
from startups.config import settings
from startups.database import get_db
from sqlalchemy.orm import Session
from job.jobModels import Job
from job.jobSchemas import JobFileValidation, JobCreated


async def create_routing_job(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Create a routing job with file validation"""
    
    # 1. File Validation
    try:
        # Get file extension
        extension = Path(file.filename).suffix.lower()
        
        # Get file size by seeking to end
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning
        
        # Validate using schema
        file_validation = JobFileValidation(
            filename=file.filename,
            file_size=file_size
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"File validation failed: {str(e)}")
    
    # 2. Path Setup
    original_filename = Path(file.filename).name
    upload_dir = Path(settings.UPLOAD_DIR)
    job_id = uuid.uuid4()
    # file_path = f"{job_id}{extension}"
    # file_path = original_filename
    unique_filename = f"{job_id}_{file.filename}"
    file_path = upload_dir / unique_filename
    
    # Ensure upload directory exists
    upload_dir.mkdir(parents=True, exist_ok=True)

    # 3. Save File to Disk
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File storage failed: {str(e)}")

    # 4. Persist to Database
    try:
        new_job = Job(
            id=job_id,
            file=original_filename,
            file_path=str(file_path),
            status="PENDING"
        )
        
        db.add(new_job)
        db.commit()
        db.refresh(new_job)
    except Exception as e:
        # Clean up uploaded file if DB operation fails
        if file_path.exists():
            file_path.unlink()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database operation failed: {str(e)}")
    
    return {
        "id": new_job.id,
        "status": new_job.status,
        "created_at": new_job.created_at,
        "file": new_job.file_path,
        "detail": "File saved and job record created."
    }

async def get_job(job_id: str, db: Session = Depends(get_db)):
    """Retrieve job details by ID"""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

async def get_jobs(db: Session = Depends(get_db)):
    """Retrieve all jobs"""
    jobs = db.query(Job).all()
    return jobs

async def analyze_geometry(job_id: str, db: Session = Depends(get_db)):

    job = await get_job(job_id, db)
    print(job.file_path)


    # Normalize Geometry
    obstacles = []
    if job.file.endswith(".ifc"):
        obstacles = parse_ifc_to_internal(job.file_path)
    elif job.file.endswith(".dxf"):
        obstacles = parse_dxf_to_internal(job.file_path)

    print(obstacles)

    """Placeholder for geometry analysis logic"""
    
    
    # Placeholder: Implement geometry analysis logic here
    # For now, just return a success message
    return {"detail": f"Geometry analysis for job {job_id} is not yet implemented."}
