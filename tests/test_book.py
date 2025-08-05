import pytest

# Create a book as admin
def test_create_book(client, admin_token_headers, test_bookstore):
    book_data = {
        "name": "Test Book",
        "author": "John Doe",
        "description": "A test description",
        "price": 9.99,
        "stock": 10,
        "store_id": test_bookstore["id"]
    }
    response = client.post("/books/", json=book_data, headers=admin_token_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["name"] == "Test Book"
    assert data["data"]["store_id"] == test_bookstore["id"]

# Get book by ID (employee or admin)
def test_get_book_by_id(client, employee_token_headers, created_book):
    response = client.get(f"/books/{created_book['id']}", headers=employee_token_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["id"] == created_book["id"]

# Update book
def test_update_book(client, employee_token_headers, created_book):
    update_data = {"stock": 15}
    response = client.put(f"/books/{created_book['id']}", json=update_data, headers=employee_token_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["stock"] == 15

# Delete book
def test_delete_book(client, admin_token_headers, created_book):
    response = client.delete(f"/books/{created_book['id']}", headers=admin_token_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
