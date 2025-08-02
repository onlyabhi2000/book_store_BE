from pydantic import BaseModel
from typing import List , Optional
from app.schemas.cart_item import CartItemOut


class CartCreate(BaseModel):
    customer_id: int

class CartOut(BaseModel):
    id: int
    customer_id: int
    items: List[CartItemOut] = []

    class Config:
        from_attributes = True