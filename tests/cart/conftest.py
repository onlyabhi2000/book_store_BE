import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.database import Base
from app.core.customer_deps import get_db
from app.schemas.customer import CustomerRegister
from app.schemas.auth import UserCreate
from app.core.security import create_access_token
from app.crud.user import create_user

# -------------------
# TEST DB SETUP
# -------------------
TEST_DATABASE_URL = "postgresql://sachin:sachin@localhost:5432/book_store_test"
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Drop & recreate schema for clean slate
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

# Override DB dependency
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db


# -------------------
# FIXTURES
# -------------------
@pytest.fixture(scope="module")
def client():
    """FastAPI test client"""
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def customer_token_headers(client):
    """Register & login a test customer, return auth headers"""
    customer_data = {
        "name": "Cart Tester",
        "email": "carttester@example.com",
        "phone": "1234567890",
        "address": "Cart Street",
        "password": "password"
    }
    # Register
    client.post("/customers/register", json=customer_data)

    # Login
    login_resp = client.post("/customers/login", json={
        "email": customer_data["email"],
        "password": customer_data["password"]
    })
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_bookstore(client, admin_token_headers):
    """Create a bookstore for test books"""
    store_data = {"name": "Cart Test Store", "address": "123 Test Street"}
    resp = client.post("/bookstores/", json=store_data, headers=admin_token_headers)
    return resp.json()["data"]


@pytest.fixture
def test_book(client, admin_token_headers, test_bookstore):
    """Create a book for cart item testing"""
    book_data = {
        "name": "Cart Test Book",
        "author": "John Doe",
        "description": "Book for cart tests",
        "price": 9.99,
        "stock": 10,
        "store_id": test_bookstore["id"]
    }
    resp = client.post("/books/", json=book_data, headers=admin_token_headers)
    return resp.json()["data"]


@pytest.fixture
def fresh_cart(client, customer_token_headers):
    """Create a fresh cart for the logged-in customer"""
    client.delete("/cart/", headers=customer_token_headers)  # Clear any existing
    resp = client.post("/cart/", headers=customer_token_headers)
    return resp.json()["data"]


@pytest.fixture
def fresh_cart_item(client, customer_token_headers, test_book, fresh_cart):
    """Add a fresh cart item"""
    item_data = {"book_id": test_book["id"], "quantity": 2}
    resp = client.post("/cart-items/", json=item_data, headers=customer_token_headers)
    return resp.json()["data"]


@pytest.fixture(scope="module")
def admin_token_headers():
    """Create an admin user for adding books/stores"""
    db = TestingSessionLocal()
    admin_data = UserCreate(
        name="Admin Cart",
        email="admincart@example.com",
        password="password",
        role="admin"
    )
    admin = create_user(db, admin_data)
    token = create_access_token({"sub": str(admin.id)})
    return {"Authorization": f"Bearer {token}"}
