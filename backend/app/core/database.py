from collections.abc import Iterator
from os import getenv

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session

class Base(DeclarativeBase):
    pass

database_url = getenv("DATABASE_URL", "sqlite:///./support_ticket_portal.db")
engine = create_engine(database_url)

@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, _connection_record):
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys = ON")
    finally:
        cursor.close()


def get_db() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
