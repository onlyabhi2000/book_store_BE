# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.deps import get_db
from app.core.database import Base
from app.schemas.auth import UserCreate
from app.crud.user import create_user
from app.core.security import create_access_token
from app.models.user import RoleEnum

# Test DB URL
TEST_DATABASE_URL = "postgresql://sachin:sachin@localhost:5432/book_store_test"

# Engine & Session
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Reset DB before tests
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

# Override DB dependency for app
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db


# ---------- GLOBAL FIXTURES ----------
@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def token_headers():
    """Employee token"""
    db = TestingSessionLocal()
    user_data = UserCreate(
        name="Test User",
        email="testuser@example.com",
        password="password",
        role=RoleEnum.employee
    )
    user = create_user(db, user_data)
    token = create_access_token({"sub": str(user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="module")
def admin_token_headers():
    """Admin token"""
    db = TestingSessionLocal()
    admin_data = UserCreate(
        name="Admin User",
        email="admin@example.com",
        password="password",
        role=RoleEnum.admin
    )
    admin = create_user(db, admin_data)
    token = create_access_token({"sub": str(admin.id)})
    return {"Authorization": f"Bearer {token}"}


# ---------- BOOKSTORE / BOOK FIXTURES ----------
@pytest.fixture
def test_bookstore(client, admin_token_headers):
    store_data = {"name": "Test Store", "address": "123 Test Street"}
    response = client.post("/bookstores/", json=store_data, headers=admin_token_headers)
    return response.json()["data"]

@pytest.fixture
def created_book(client, admin_token_headers, test_bookstore):
    book_data = {
        "name": "Initial Book",
        "author": "Jane Doe",
        "description": "Before update",
        "price": 19.99,
        "stock": 5,
        "store_id": test_bookstore["id"]
    }
    response = client.post("/books/", json=book_data, headers=admin_token_headers)
    return response.json()["data"]

@pytest.fixture
def employee_token_headers(client):
    """Logs in or creates an employee"""
    from app.crud.user import get_user_by_email, create_user
    from app.schemas.auth import UserCreate

    db = TestingSessionLocal()
    email = "employee@example.com"
    user = get_user_by_email(db, email)
    if not user:
        create_user(db, UserCreate(
            name="Employee User",
            email=email,
            password="password",
            role=RoleEnum.employee
        ))

    login_data = {"email": email, "password": "password"}
    response = client.post("/auth/login", json=login_data)
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ---------- CUSTOMER FIXTURES ----------
@pytest.fixture
def create_customer_data():
    return {
        "name": "John Customer",
        "email": "customer@example.com",
        "phone": "1234567890",
        "address": "123 Main Street",
        "password": "password"
    }

@pytest.fixture
def customer_token_headers(client, create_customer_data):
    """Registers and logs in a customer, returns token header"""
    # Register customer
    client.post("/customers/register", json=create_customer_data)
    # Login
    login_data = {
        "email": create_customer_data["email"],
        "password": create_customer_data["password"]
    }
    response = client.post("/customers/login", json=login_data)
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
