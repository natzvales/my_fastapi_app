from fastapi import APIRouter
from auth.routes import router as auth_router
from job.jobRoute import router as job_route
from tests.testroutes import router as test_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(job_route)
api_router.include_router(test_router)
# api_router.include_router(users.router, prefix="/users", tags=["Users"])