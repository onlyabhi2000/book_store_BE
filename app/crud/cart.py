from sqlalchemy.orm import Session
from app.models.cart import Cart
from typing import Optional

def create_cart(db: Session, customer_id: int) -> Cart:
    """Create a cart for a specific customer"""
    db_cart = Cart(customer_id=customer_id)
    db.add(db_cart)
    db.commit()
    db.refresh(db_cart)
    return db_cart

def get_cart_by_customer(db: Session, customer_id: int) -> Optional[Cart]:
    """Get cart by customer ID"""
    return db.query(Cart).filter(Cart.customer_id == customer_id).first()

def get_or_create_cart(db: Session, customer_id: int) -> Cart:
    """Get existing cart or create new one for customer"""
    existing_cart = get_cart_by_customer(db, customer_id)
    if existing_cart:
        return existing_cart
    return create_cart(db, customer_id)

def delete_cart(db: Session, customer_id: int) -> bool:
    """Delete customer's cart"""
    cart = get_cart_by_customer(db, customer_id)
    if cart:
        db.delete(cart)
        db.commit()
        return True
    return False