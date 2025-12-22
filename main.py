from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from startups.database import Base, engine
from startups.api import api_router

Base.metadata.create_all(bind=engine)

app = FastAPI()

origins = [
    "http://localhost",
    "http://localhost:3000", # Example client running on port 3000
    # Add other origins as needed
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, OPTIONS, etc.)
    allow_headers=["*"],  # Allows all headers (important for preflight)
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "FastAPI app is running!"}

@app.get("/health", summary="Health check")
def health_check():
    return {
        "status": "ok",
        "service": "fastapi_app"
    }