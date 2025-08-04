# from sqlalchemy.orm import Session
# from app.models.cart_item import CartItem
# from app.schemas.cart_item import CartItemCreate, CartItemUpdate

# def add_cart_item(db : Session , item : CartItemCreate):
#     existing = db.query(CartItem).filter(
#         CartItem.cart_id == item.cart_id,
#         CartItem.book_id == item.book_id
#     ).first()
#     if existing:
#         existing.quantity += item.quantity
#         db.commit()
#         db.refresh(existing)
#         return existing
#     db_item = CartItem(**item.dict_dump())
#     db.add(db_item)
#     db.commit()
#     db.refresh(db_item)
#     return db_item

# def update_cart_item(db: Session, item_id: int, update: CartItemUpdate):
#     item = db.query(CartItem).get(item_id)
#     if item:
#         item.quantity = update.quantity
#         db.commit()
#         db.refresh(item)
#     return item

# def delete_cart_item(db: Session, item_id: int):
#     item = db.query(CartItem).get(item_id)
#     if item:
#         db.delete(item)
#         db.commit()

        


from sqlalchemy.orm import Session
from app.models.cart_item import CartItem
from app.models.cart import Cart
from app.schemas.cart_item import CartItemCreate, CartItemUpdate
from typing import List, Optional

def add_cart_item(db: Session, cart_id: int, item: CartItemCreate) -> CartItem:
    """Add item to cart or update quantity if item already exists"""
    # Check if item already exists in cart
    existing = db.query(CartItem).filter(
        CartItem.cart_id == cart_id,
        CartItem.book_id == item.book_id
    ).first()
    
    if existing:
        # Update quantity if item already exists
        existing.quantity += item.quantity
        db.commit()
        db.refresh(existing)
        return existing
    
    # Create new cart item
    db_item = CartItem(
        cart_id=cart_id,
        book_id=item.book_id,
        quantity=item.quantity
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def get_cart_item_by_id(db: Session, item_id: int) -> Optional[CartItem]:
    """Get cart item by ID"""
    return db.query(CartItem).filter(CartItem.id == item_id).first()

def get_cart_items_by_customer(db: Session, customer_id: int) -> List[CartItem]:
    """Get all cart items for a customer"""
    return db.query(CartItem).join(Cart).filter(Cart.customer_id == customer_id).all()

def update_cart_item(db: Session, item_id: int, customer_id: int, update: CartItemUpdate) -> Optional[CartItem]:
    """Update cart item quantity (only if it belongs to the customer)"""
    item = db.query(CartItem).join(Cart).filter(
        CartItem.id == item_id,
        Cart.customer_id == customer_id
    ).first()
    
    if item:
        item.quantity = update.quantity
        db.commit()
        db.refresh(item)
    return item

def delete_cart_item(db: Session, item_id: int, customer_id: int) -> bool:
    """Delete cart item (only if it belongs to the customer)"""
    item = db.query(CartItem).join(Cart).filter(
        CartItem.id == item_id,
        Cart.customer_id == customer_id
    ).first()
    
    if item:
        db.delete(item)
        db.commit()
        return True
    return False

def clear_cart_items(db: Session, customer_id: int) -> bool:
    """Clear all items from customer's cart"""
    items_deleted = db.query(CartItem).join(Cart).filter(
        Cart.customer_id == customer_id
    ).delete(synchronize_session=False)
    
    db.commit()
    return items_deleted > 0

def get_cart_item_by_book(db: Session, customer_id: int, book_id: int) -> Optional[CartItem]:
    """Get specific cart item by customer and book"""
    return db.query(CartItem).join(Cart).filter(
        Cart.customer_id == customer_id,
        CartItem.book_id == book_id
    ).first()