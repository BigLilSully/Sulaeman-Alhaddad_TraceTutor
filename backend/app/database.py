import os
from typing import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session, declarative_base, sessionmaker


DEFAULT_DATABASE_URL = "sqlite:///./tracetutor.db"

Base = declarative_base()
engine = create_engine(
    os.getenv("TRACETUTOR_DATABASE_URL", DEFAULT_DATABASE_URL),
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def configure_database(database_url: str) -> None:
    global engine, SessionLocal
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    if "exercises" in inspector.get_table_names():
        exercise_columns = {column["name"] for column in inspector.get_columns("exercises")}
        if "hints" not in exercise_columns:
            with engine.begin() as connection:
                connection.execute(
                    text("ALTER TABLE exercises ADD COLUMN hints JSON NOT NULL DEFAULT '[]'")
                )
