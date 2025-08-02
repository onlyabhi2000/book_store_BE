from sqlalchemy.orm import Session
from app.models.cart_item import CartItem
from app.schemas.cart_item import CartItemCreate, CartItemUpdate

def add_cart_item(db : Session , item : CartItemCreate):
    existing = db.query(CartItem).filter(
        CartItem.cart_id == item.cart_id,
        CartItem.book_id == item.book_id
    ).first()
    if existing:
        existing.quantity += item.quantity
        db.commit()
        db.refresh(existing)
        return existing
    db_item = CartItem(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def update_cart_item(db: Session, item_id: int, update: CartItemUpdate):
    item = db.query(CartItem).get(item_id)
    if item:
        item.quantity = update.quantity
        db.commit()
        db.refresh(item)
    return item

def delete_cart_item(db: Session, item_id: int):
    item = db.query(CartItem).get(item_id)
    if item:
        db.delete(item)
        db.commit()

        


