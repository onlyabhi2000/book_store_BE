from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class BookBase(BaseModel):
    name: Optional[str] = Field(None, max_length=50)
    author: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = Field(None, max_length=100)
    price: float
    stock: int
    store_id: int

class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    name: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    store_id: Optional[int] = None


class BookResponse(BookBase):
    id: int
    added_at: datetime

    class Config:
        from_attributes = True

