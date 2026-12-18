from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..users.model import User

password_hasher = PasswordHash.recommended()

def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.username == username))
    stored_hash = user.password_hash if user is not None else ''
    is_valid_password = password_hasher.verify(password, stored_hash)

    if user is None or not is_valid_password:
        return None

    return user
