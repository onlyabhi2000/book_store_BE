# tests/test_user.py
def test_get_current_user(client, token_headers):
    response = client.get("/users/me", headers=token_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "testuser@example.com"
    assert data["role"] == "employee"

def test_get_all_users_unauthorized(client, token_headers):
    response = client.get("/users/", headers=token_headers)
    assert response.status_code == 403 

def test_get_all_users_authorized(client, admin_token_headers):
    response = client.get("/users/", headers=admin_token_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert any(user["email"] == "admin@example.com" for user in data)
