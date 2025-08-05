# tests/conftest.py


from app.main import app
from app.core.database import Base

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.deps import get_db


# ✅ Test database URL (hardcoded)
TEST_DATABASE_URL = "postgresql://sachin:sachin@localhost:5432/book_store_test"

# ✅ Create engine and session
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ✅ Create all tables before tests
Base.metadata.drop_all(bind=engine) 
Base.metadata.create_all(bind=engine)

# ✅ Dependency override
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# ✅ Test client fixture
@pytest.fixture(scope="module")
def test_client():
    with TestClient(app) as client:
        yield client
