import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.connection import get_db
from app.main import app
from app.modules.loans import models  # noqa: F401  (registers the tables)
from app.modules.loans.dependencies import get_current_user_id


@pytest.fixture()
def client():
    """A test client wired to a fresh in-memory database, logged in as user 1."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user_id] = lambda: 1
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture()
def login_as():
    """Switch which user the next requests are made as."""

    def _login(user_id: int):
        app.dependency_overrides[get_current_user_id] = lambda: user_id

    return _login