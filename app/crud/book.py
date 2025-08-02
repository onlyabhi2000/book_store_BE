from sqlalchemy.orm import Session
from app.models.book import Book
from app.schemas.book import BookCreate , BookUpdate

def create_book(db: Session , book: BookCreate):
    db_book = Book(**book.model_dump())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def get_book_by_id(db: Session , book_id: int):
    return db.query(Book).filter(Book.id == book_id).first()

def update_book(db: Session , book_id: int , book: BookUpdate):
    db_book = get_book_by_id(db, book_id)
    if db_book:
        for field, value in book.model_dump(exclude_unset=True).items():
            setattr(db_book, field, value)
        db.commit()
        db.refresh(db_book)
        return db_book
    return None

def delete_book(db: Session , book_id: int):
    db_book = get_book_by_id(db, book_id)
    if db_book:
        db.delete(db_book)
        db.commit()
        return True
    return False