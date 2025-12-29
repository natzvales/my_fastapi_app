from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from startups.database import get_db
from auth import schemas, service
from auth.currentUser import get_current_user


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", 
            summary="Register a new user",
            description="Create a new user account",
            response_model=schemas.UserOut)
async def register(user_data: schemas.RegisterUser, db: Session = Depends(get_db)):
    return await service.register_user(user_data, db)


@router.post("/login",
             summary="User login",
             description="Authenticate user and return access token",
             response_model=schemas.Token)
async def login(credentials: schemas.LoginUser, db: Session = Depends(get_db)):
    return await service.login_user(credentials, db)

@router.get("/me",
            summary="Get current user",
            response_model=schemas.UserOut)
async def get_current_user_route(current_user: schemas.UserOut = Depends(get_current_user)):
    return current_user

# @router.get("/test-token",
#             summary="Test token",
#             description="Test if the token is valid")
# async def test_token(payload: dict = Depends(verify_token)):
#     return {"message": "Token is valid", "payload": payload}

@router.post("/refresh",
             summary="Refresh access token",
             description="Refresh the access token using a refresh token",
             response_model=schemas.Token)
async def refresh_token(refresh_token: str):
    return await service.refresh_access_token(refresh_token)

@router.post("/forgot-password",
             summary="Forgot Password",
             description="Initiate password reset process",
             )
async def forgot_password(email: schemas.ForgotPasswordRequest, db: Session = Depends(get_db)):
    return await service.initiate_password_reset(email, db)
    # return {"message": "Reset link sent."}

@router.get("/verify-reset-token/{token}",
             summary="Verify Reset Token",
             description="Verify the password reset token")
async def verify_reset_token(token: str, db: Session = Depends(get_db)):    
    return {"message": "Token is valid"}
    # return await service.verify_reset_token(token, db) 

@router.post("/reset-password",
             summary="Reset Password",
             description="Reset password using the reset token")
async def reset_password(request: schemas.ResetPasswordRequest, db: Session = Depends(get_db)):   
    return await service.reset_password(request, db)