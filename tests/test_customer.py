# tests/test_customer.py
def test_register_customer(client, create_customer_data):
    response = client.post("/customers/register", json=create_customer_data)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == create_customer_data["email"]
    assert data["name"] == create_customer_data["name"]

def test_register_customer_duplicate(client, create_customer_data):
    response = client.post("/customers/register", json=create_customer_data)
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"

def test_login_customer_success(client, create_customer_data):
    login_data = {
        "email": create_customer_data["email"],
        "password": create_customer_data["password"]
    }
    response = client.post("/customers/login", json=login_data)
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_customer_wrong_password(client, create_customer_data):
    login_data = {
        "email": create_customer_data["email"],
        "password": "wrongpassword"
    }
    response = client.post("/customers/login", json=login_data)
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"

def test_get_customer_profile(client, customer_token_headers):
    response = client.get("/customers/me", headers=customer_token_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "customer@example.com"

def test_update_customer_profile(client, customer_token_headers):
    update_data = {"name": "Updated Name", "address": "New Address"}
    response = client.put("/customers/update", json=update_data, headers=customer_token_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"
    assert response.json()["address"] == "New Address"
