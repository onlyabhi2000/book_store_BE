def test_add_item_to_cart(client, customer_token_headers, test_book, fresh_cart):
    item_data = {"book_id": test_book["id"], "quantity": 3}
    resp = client.post("/cart-items/", json=item_data, headers=customer_token_headers)
    data = resp.json()
    assert resp.status_code == 201
    assert data["success"] is True
    assert data["data"]["book_id"] == test_book["id"]
    assert data["data"]["quantity"] == 3


def test_get_my_cart_items(client, customer_token_headers, fresh_cart_item):
    resp = client.get("/cart-items/", headers=customer_token_headers)
    data = resp.json()
    assert resp.status_code == 200
    assert isinstance(data["data"], list)
    assert len(data["data"]) > 0


def test_update_cart_item(client, customer_token_headers, fresh_cart_item):
    item_id = fresh_cart_item["id"]
    update_data = {"quantity": 5}
    resp = client.put(f"/cart-items/{item_id}", json=update_data, headers=customer_token_headers)
    data = resp.json()
    assert resp.status_code == 200
    assert data["data"]["quantity"] == 5


def test_remove_item_from_cart(client, customer_token_headers, fresh_cart_item):
    item_id = fresh_cart_item["id"]
    resp = client.delete(f"/cart-items/{item_id}", headers=customer_token_headers)
    data = resp.json()
    assert resp.status_code == 200
    assert data["success"] is True


def test_clear_cart(client, customer_token_headers, test_book, fresh_cart):
    # Add 2 items
    client.post("/cart-items/", json={"book_id": test_book["id"], "quantity": 1}, headers=customer_token_headers)
    resp = client.delete("/cart-items/", headers=customer_token_headers)
    data = resp.json()
    assert resp.status_code == 200
    assert data["success"] is True


def test_get_cart_item_by_book(client, customer_token_headers, test_book, fresh_cart):
    # Add item
    client.post("/cart-items/", json={"book_id": test_book["id"], "quantity": 2}, headers=customer_token_headers)
    resp = client.get(f"/cart-items/book/{test_book['id']}", headers=customer_token_headers)
    data = resp.json()
    assert resp.status_code == 200
    assert data["data"]["book_id"] == test_book["id"]
