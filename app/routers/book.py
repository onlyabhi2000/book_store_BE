from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.book import BookCreate, BookUpdate
from app.crud import book as crud
from app.core.deps import get_db
from app.schemas.response import APIResponse
from app.schemas.book import BookResponse
from app.services.user_role_service import admin_only , employee_or_admin

router = APIRouter(prefix="/books", tags=["Books"])

@router.post("/", response_model=APIResponse[BookResponse])
def create(book : BookCreate , db: Session = Depends(get_db), only_admin=Depends(admin_only)):
    new_book = crud.create_book(db , book)
    return APIResponse(
        error_code=0,
        success=True,
        message="Book created successfully",
        data=new_book
    )

@router.get("/{book_id}", response_model=APIResponse[BookResponse])
def get_by_id(book_id: int, db: Session = Depends(get_db), admin_or_employee=Depends(employee_or_admin)):
    book = crud.get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return APIResponse(
        error_code=0,
        success=True,
        message="Book retrieved successfully",
        data=book
    )

@router.put("/{book_id}", response_model=APIResponse[BookResponse])
def update(book_id: int, book: BookUpdate, db: Session = Depends(get_db),admin_or_employee=Depends(employee_or_admin)):
    updated_book = crud.update_book(db, book_id, book)
    if not updated_book:
        raise HTTPException(status_code=404, detail="Book not found")
    return APIResponse(
        error_code=0,
        success=True,
        message="Book updated successfully",
        data=updated_book
    )

@router.delete("/{book_id}", response_model=APIResponse[BookResponse])
def delete(book_id: int, db: Session = Depends(get_db),only_admin=Depends(admin_only)):
    success = crud.delete_book(db, book_id)
    if not success:
        raise HTTPException(status_code=404, detail="Book not found")
    return APIResponse(
        error_code=0,
        success=True,
        message="Book deleted successfully",
        data=None
    )