from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

class PaymentCreate(BaseModel):
    """Schema for creating a payment"""
    order_id: int = Field(..., gt=0, description="Order ID must be positive")
    amount: float = Field(..., gt=0, description="Payment amount must be positive")

class PaymentOut(BaseModel):
    """Schema for payment response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    order_id: int
    amount: float
    paid_at: datetime

class PaymentUpdate(BaseModel):
    """Schema for updating payment"""
    amount: Optional[float] = Field(None, gt=0, description="Payment amount must be positive")