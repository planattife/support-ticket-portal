from typing import Literal

from pydantic import BaseModel

from ..users.model import UserRole

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"

class CurrentUserResponse(BaseModel):
    username: str
    role: UserRole