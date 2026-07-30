import pytest

from app import database
from app.main import initialize_database


@pytest.fixture()
def db_session(tmp_path):
    database.configure_database(f"sqlite:///{tmp_path / 'tracetutor_test.db'}")
    initialize_database()
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()
