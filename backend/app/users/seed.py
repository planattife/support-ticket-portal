from pathlib import Path

from dotenv import dotenv_values
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import engine
from app.users.model import User, UserRole

DEMO_USERS = (
    ("demo_employee", UserRole.EMPLOYEE),
    ("demo_employee02", UserRole.EMPLOYEE),
    ("demo_support", UserRole.SUPPORT),
)

def main() -> None:
    env_file = Path(__file__).resolve().parents[2] / ".env"
    password = dotenv_values(env_file).get("DEMO_PASSWORD")
    if not password:
        raise SystemExit("DEMO_PASSWORD not set.")

    password_hasher = PasswordHash.recommended()
    created = []

    with Session(engine) as session, session.begin():
        for username, role in DEMO_USERS:
            existing_id = session.scalar(
                select(User.id).where(User.username == username)
            )
            if existing_id is not None:
                continue

            session.add(
                User(
                    username=username,
                    password_hash=password_hasher.hash(password),
                    role=role
                )
            )

            created.append(username)

    for username in created:
        print(f"Created {username}")

if __name__ == "__main__":
    main()
