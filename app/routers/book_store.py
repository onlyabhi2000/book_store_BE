from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.book_store import BookStoreCreate, BookStoreResponse
from app.crud import book_store as crud
from app.core.deps import get_db
from app.schemas.response import APIResponse

router = APIRouter(prefix="/bookstores", tags=["Bookstores"])


# @router.post("/", response_model=BookStoreResponse)
# def create(bookstore: BookStoreCreate, db: Session = Depends(get_db)):
#     return crud.create_bookstore(db, bookstore)



@router.post("/", response_model=APIResponse[BookStoreResponse])
def create(bookstore: BookStoreCreate, db: Session = Depends(get_db)):
    new_store = crud.create_bookstore(db, bookstore)
    return APIResponse(
        error_code=0,
        success=True,
        message="Bookstore created successfully",
        data=new_store
    )