def test_create_bookstore(client):
    payload = {
        "name": "Test Bookstore",
        "address": "test address"
    }
    response = client.post("/bookstores/", json=payload)

    assert response.status_code == 200
    assert response.json()["data"]["name"] == payload["name"]
