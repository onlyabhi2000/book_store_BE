from sqlalchemy.orm import Session
from app.models.book_store import BookStore
from app.schemas.book_store import BookStoreCreate

def create_bookstore(db: Session, bookstore: BookStoreCreate):
    db_bookstore = BookStore(**bookstore.model_dump())
    db.add(db_bookstore)
    db.commit()
    db.refresh(db_bookstore)
    return db_bookstore