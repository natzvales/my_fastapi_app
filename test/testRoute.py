from fastapi import APIRouter, Depends
from auth.currentUser import get_current_user
from auth.schemas import UserOut

router = APIRouter(prefix="/test", tags=["Test"])


@router.get("/open", summary="Open test route")
def open_route():
    return {"message": "This is an open route."}


@router.get("/protected", summary="Protected test route", response_model=UserOut)
def protected_route(current_user: UserOut = Depends(get_current_user)):
    return current_user
