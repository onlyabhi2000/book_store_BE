from pydantic import BaseModel
from app.models.book_store import BookStore

class BookStoreCreate(BaseModel):
    name: str
    address: str

class BookStoreResponse(BaseModel):
    id: int
    name: str
    address: str
    