from sqlalchemy.orm import Session
from app.models.cart import Cart
from app.schemas.cart import CartCreate



def create_cart(db: Session, cart: CartCreate) -> Cart:
    db_cart = Cart(**cart.model_dump())
    db.add(db_cart)
    db.commit()
    db.refresh(db_cart)
    return db_cart

def get_cart_by_customer(db: Session, customer_id: int):
    return db.query(Cart).filter(Cart.customer_id == customer_id).first()