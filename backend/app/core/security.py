import os
from datetime import UTC, datetime, timedelta

import jwt
from dotenv import dotenv_values

JWT_ALGORITH = "HS256"
ACCESS_TOKEN_LIFETIME = timedelta(minutes=30)

JWT_SECRET = dotenv_values(".env")["JWT_SECRET"]
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET not set")

def create_access_token(user_id: int) -> str:
    return jwt.encode(
        {
            "sub": str(user_id),
            "exp": datetime.now(UTC) + ACCESS_TOKEN_LIFETIME,
        },
        JWT_SECRET,
        algorithm=JWT_ALGORITH,
    )

def decode_access_token(token: str) -> int:
    claims = jwt.decode(
        token,
        JWT_SECRET,
        algorithms=[JWT_ALGORITH],
        options={"required": ["sub", "exp"]},
    )
    return int(claims["sub"])