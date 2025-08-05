def test_create_cart(client, customer_token_headers):
    response = client.post("/cart/", headers=customer_token_headers)
    data = response.json()
    assert response.status_code in (200, 201)
    assert data["success"] is True
    assert "id" in data["data"]


def test_get_my_cart(client, customer_token_headers):
    response = client.get("/cart/", headers=customer_token_headers)
    data = response.json()
    assert response.status_code == 200
    assert data["success"] is True
    assert data["data"]["customer_id"] is not None


def test_get_or_create_cart(client, customer_token_headers):
    response = client.get("/cart/or-create", headers=customer_token_headers)
    data = response.json()
    assert response.status_code == 200
    assert data["success"] is True


def test_delete_my_cart(client, customer_token_headers):
    response = client.delete("/cart/", headers=customer_token_headers)
    data = response.json()
    assert response.status_code == 200
    assert data["success"] is True
