# from pydantic import BaseModel

# class CartItemCreate(BaseModel):
#     cart_id: int
#     book_id: int
#     quantity: int

# class CartItemUpdate(BaseModel):
#     quantity: int

# class CartItemOut(BaseModel):
#     id: int
#     cart_id: int
#     book_id: int
#     quantity: int

#     class Config:
#         from_attributes = True



from pydantic import BaseModel, ConfigDict, Field
from typing import Optional

class CartItemCreate(BaseModel):
    """Schema for adding item to cart - cart_id will be determined from authenticated customer"""
    book_id: int = Field(..., gt=0, description="Book ID must be positive")
    quantity: int = Field(..., gt=0, description="Quantity must be positive")

class CartItemUpdate(BaseModel):
    """Schema for updating cart item quantity"""
    quantity: int = Field(..., gt=0, description="Quantity must be positive")

class CartItemOut(BaseModel):
    """Schema for cart item response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    cart_id: int
    book_id: int
    quantity: int
    # You can add book details here if needed
    # book: Optional[BookOut] = None

class CartItemWithBook(BaseModel):
    """Schema for cart item with book details"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    cart_id: int
    book_id: int
    quantity: int
    book: Optional[dict] = None  # Will contain book details