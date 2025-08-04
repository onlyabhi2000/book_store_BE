from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from app.schemas.cart_item import CartItemOut

class CartCreate(BaseModel):
    """Schema for creating a cart - customer_id will be taken from authenticated user"""
    pass  # No fields needed as customer_id comes from JWT token

class CartOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    customer_id: int
    items: List[CartItemOut] = []

class CartResponse(BaseModel):
    """Response schema for cart operations"""
    message: str
    cart: Optional[CartOut] = None