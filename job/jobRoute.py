from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from startups.database import get_db
from job import jobSchemas, jobService


router = APIRouter(prefix="/jobs", tags=["Jobs"])

@router.post("/",
             summary="Create a new routing job",
             description="Upload a file to create a new routing job",
             response_model=jobSchemas.JobCreated)
async def create_job(file: UploadFile = File(...), db: Session = Depends(get_db)):
    return await jobService.create_routing_job(file=file, db=db)

@router.get("/{job_id}",
            summary="Get job details",
            description="Retrieve details of a specific job by its ID",
            response_model=jobSchemas.JobResponse)
async def get_job(job_id: str, db: Session = Depends(get_db)):
    return await jobService.get_job(job_id=job_id, db=db)

@router.get("/",
            summary="List of jobs",
            description="Retrieve a list of jobs, can also search by its name and filter by status and date",
            response_model=list[jobSchemas.JobResponseList])
async def list_jobs(db: Session = Depends(get_db)):
    return await jobService.get_jobs(db=db)

@router.post("/{job_id}/process")
async def process_job(job_id: str, db: Session = Depends(get_db)):
    return await jobService.analyze_geometry(job_id=job_id, db=db)
# @router.post("/register", response_model=schemas.UserOut)
# async def register(user_data: schemas.RegisterUser, db: Session = Depends(get_db)):
#     return await service.register_user(user_data, db)


# @router.post("/login", response_model=schemas.Token)
# async def login(credentials: schemas.LoginUser, db: Session = Depends(get_db)):
#     return await service.login_user(credentials, db)






