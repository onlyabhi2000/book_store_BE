import pytest
from fastapi.testclient import TestClient

class TestOrders:
    
    def test_create_order_direct_success(self, client: TestClient, customer_token_headers, created_book):
        """Test creating order directly with valid data"""
        order_data = {
            "items": [
                {
                    "book_id": created_book["id"],
                    "quantity": 2
                }
            ]
        }
        
        response = client.post("/orders/direct", json=order_data, headers=customer_token_headers)
        
        assert response.status_code == 201
        data = response.json()
        assert data["customer_id"] is not None
        assert data["payment_status"] == "pending"
        assert data["total_price"] > 0
        assert len(data["items"]) == 1
        assert data["items"][0]["book_id"] == created_book["id"]
        assert data["items"][0]["quantity"] == 2

    def test_create_order_direct_insufficient_stock(self, client: TestClient, customer_token_headers, created_book):
        """Test creating order with insufficient stock"""
        order_data = {
            "items": [
                {
                    "book_id": created_book["id"],
                    "quantity": 100  # More than available stock
                }
            ]
        }
        
        response = client.post("/orders/direct", json=order_data, headers=customer_token_headers)
        
        assert response.status_code == 400
        assert "Insufficient stock" in response.json()["detail"]

    def test_create_order_direct_invalid_book(self, client: TestClient, customer_token_headers):
        """Test creating order with non-existent book"""
        order_data = {
            "items": [
                {
                    "book_id": 999,  # Non-existent book
                    "quantity": 1
                }
            ]
        }
        
        response = client.post("/orders/direct", json=order_data, headers=customer_token_headers)
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"]

    def test_create_order_direct_empty_items(self, client: TestClient, customer_token_headers):
        """Test creating order with empty items list"""
        order_data = {"items": []}
        
        response = client.post("/orders/direct", json=order_data, headers=customer_token_headers)
        
        assert response.status_code == 422  # Validation error

    def test_create_order_from_cart_success(self, client: TestClient, customer_token_headers, created_book):
        """Test creating order from cart"""
        # First create/get cart
        client.post("/cart/or-create", headers=customer_token_headers)
        
        # Add item to cart
        cart_item_data = {
            "book_id": created_book["id"],
            "quantity": 1
        }
        client.post("/cart/items/", json=cart_item_data, headers=customer_token_headers)
        
        # Create order from cart
        response = client.post("/orders/from-cart", headers=customer_token_headers)
        
        assert response.status_code == 201
        data = response.json()
        assert data["customer_id"] is not None
        assert data["payment_status"] == "pending"
        assert len(data["items"]) == 1


    def test_get_customer_orders(self, client: TestClient, customer_token_headers, created_book):
        """Test getting customer's orders"""
        # Create an order first
        order_data = {
            "items": [
                {
                    "book_id": created_book["id"],
                    "quantity": 1
                }
            ]
        }
        client.post("/orders/direct", json=order_data, headers=customer_token_headers)
        
        # Get orders
        response = client.get("/orders/", headers=customer_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_order_details(self, client: TestClient, customer_token_headers, created_book):
        """Test getting specific order details"""
        # Create an order first
        order_data = {
            "items": [
                {
                    "book_id": created_book["id"],
                    "quantity": 1
                }
            ]
        }
        create_response = client.post("/orders/direct", json=order_data, headers=customer_token_headers)
        order_id = create_response.json()["id"]
        
        # Get order details
        response = client.get(f"/orders/{order_id}", headers=customer_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == order_id
        assert data["customer_id"] is not None

    def test_get_order_details_not_found(self, client: TestClient, customer_token_headers):
        """Test getting non-existent order"""
        response = client.get("/orders/999", headers=customer_token_headers)
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]



    def test_update_payment_status_reduces_stock(self, client: TestClient, customer_token_headers, created_book, admin_token_headers):
        """Test that completing payment reduces book stock"""
        # Get initial stock
        initial_stock = created_book["stock"]
        
        # Create an order
        order_data = {
            "items": [
                {
                    "book_id": created_book["id"],
                    "quantity": 2
                }
            ]
        }
        create_response = client.post("/orders/direct", json=order_data, headers=customer_token_headers)
        order_id = create_response.json()["id"]
        
        # Complete payment
        client.patch(
            f"/orders/{order_id}/payment-status?payment_status=completed",
            headers=customer_token_headers
        )
        
        # Check stock is reduced
        book_response = client.get(f"/books/{created_book['id']}", headers=admin_token_headers)
        updated_book = book_response.json()["data"]
        assert updated_book["stock"] == initial_stock - 2

    


    def test_order_pagination(self, client: TestClient, customer_token_headers, created_book):
        """Test order pagination"""
        # Create multiple orders
        for i in range(3):
            order_data = {
                "items": [
                    {
                        "book_id": created_book["id"],
                        "quantity": 1
                    }
                ]
            }
            client.post("/orders/direct", json=order_data, headers=customer_token_headers)
        
        # Test pagination
        response = client.get("/orders/?skip=0&limit=2", headers=customer_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 2

