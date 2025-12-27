from typing import Annotated
from fastapi import Depends
from .security import oauth2_scheme, verify_token
from .services import get_user_by_username

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    username = verify_token(token)
    user = get_user_by_username(db=None, username=username)
    return user