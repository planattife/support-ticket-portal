from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.security import create_access_token, decode_access_token
from ..users.model import User
from .schemas import CurrentUserResponse, LoginRequest, TokenResponse
from .service import authenticate_user

router = APIRouter(prefix="/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)

DatabaseSession = Annotated[Session, Depends(get_db)]

def get_current_user(db: DatabaseSession, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Bearer Token is required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        user_id = decode_access_token(credentials.credentials)
    except(InvalidTokenError, ValueError) as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        ) from exc

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user

@router.post("/login")
def login(req: LoginRequest, db: DatabaseSession) -> TokenResponse:
    user = authenticate_user(db, req.username, req.password)
    if user is None:
        raise HTTPException(
                    status_code=401,
                    detail="Incorrect username or password",
                    headers={"WWW-Authenticate": "Bearer"}
                )
    return TokenResponse(access_token=create_access_token(user.id))

@router.get("/me")
def me(user: Annotated[User, Depends(get_current_user)]) -> CurrentUserResponse:
    return CurrentUserResponse(username=user.username, role=user.role)
