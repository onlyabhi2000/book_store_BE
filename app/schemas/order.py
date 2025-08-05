from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime
from enum import Enum
from app.schemas.book import BookResponse

class PaymentStatusEnum(str, Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"

class OrderItemCreate(BaseModel):
    """Schema for creating order items"""
    book_id: int = Field(..., gt=0, description="Book ID must be positive")
    quantity: int = Field(..., gt=0, description="Quantity must be positive")

class OrderItemOut(BaseModel):
    """Schema for order item response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    order_id: int
    book_id: int
    quantity: int

class OrderItemWithBook(BaseModel):
    """Schema for order item with book details"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    order_id: int
    book_id: int
    quantity: int
    book: Optional[BookResponse] = None  # Will contain book details

class OrderCreate(BaseModel):
    """Schema for creating order directly"""
    items: List[OrderItemCreate] = Field(..., min_length=1, description="Order items list cannot be empty")

class CartToOrderCreate(BaseModel):
    """Schema for creating order from cart - no fields needed as items come from cart"""
    pass

class OrderOut(BaseModel):
    """Schema for order response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    customer_id: int
    total_price: float
    payment_status: PaymentStatusEnum
    items: List[OrderItemWithBook] = []

class OrderUpdate(BaseModel):
    """Schema for updating order"""
    payment_status: Optional[PaymentStatusEnum] = None

class OrderResponse(BaseModel):
    """Response schema for order operations"""
    message: str
    order: Optional[OrderOut] = None