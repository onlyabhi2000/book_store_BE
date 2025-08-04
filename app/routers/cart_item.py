# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session
# from app.schemas.cart_item import CartItemCreate, CartItemOut, CartItemUpdate
# from app.crud import cart_item as crud_cart_item
# from app.core.deps import get_db
# from app.schemas.response import APIResponse
# from app.services.response_util import success_response

# router = APIRouter(prefix="/cart-item" , tags=["CartItem"])


# @router.post("/", response_model=APIResponse[CartItemOut])
# def add_item(item: CartItemCreate, db: Session = Depends(get_db)):
#     new_item = crud_cart_item.add_cart_item(db, item)
#     return APIResponse(
#         error_code=0,
#         success=True,
#         message="Item added to cart",
#         data=new_item
#     )

# @router.delete("/{item_id}", response_model=APIResponse[None])
# def delete_item(item_id: int, db: Session = Depends(get_db)):
#     crud_cart_item.delete_cart_item(db, item_id)
#     return APIResponse(
#         error_code=0,
#         success=True,
#         message="Item removed from cart"
#     )



# @router.put("/{item_id}", response_model=APIResponse[CartItemOut])
# def update_item(item_id: int, item: CartItemUpdate, db: Session = Depends(get_db)):
#     updated = crud_cart_item.update_cart_item(db, item_id, item)
#     if not updated:
#         raise HTTPException(status_code=404, detail="Cart item not found")
    
#     return success_response(updated, "Cart item updated successfully")



from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.schemas.cart_item import CartItemCreate, CartItemOut, CartItemUpdate
from app.crud import cart_item as crud_cart_item
from app.crud import cart as crud_cart
from app.core.customer_deps import get_db, get_current_customer
from app.schemas.response import APIResponse
from app.models.customer import Customer

router = APIRouter(prefix="/cart-items", tags=["Cart Items"])

@router.post("/", response_model=APIResponse[CartItemOut], status_code=status.HTTP_201_CREATED)
def add_item_to_cart(
    item: CartItemCreate,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Add item to authenticated customer's cart"""
    # Get or create customer's cart
    cart = crud_cart.get_or_create_cart(db, current_customer.id)
    
    # Add item to cart
    new_item = crud_cart_item.add_cart_item(db, cart.id, item)
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Item added to cart successfully",
        data=new_item
    )

@router.get("/", response_model=APIResponse[List[CartItemOut]])
def get_my_cart_items(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get all items in authenticated customer's cart"""
    items = crud_cart_item.get_cart_items_by_customer(db, current_customer.id)
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart items retrieved successfully",
        data=items
    )

@router.put("/{item_id}", response_model=APIResponse[CartItemOut])
def update_cart_item(
    item_id: int,
    item_update: CartItemUpdate,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Update quantity of item in authenticated customer's cart"""
    updated_item = crud_cart_item.update_cart_item(db, item_id, current_customer.id, item_update)
    
    if not updated_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found or doesn't belong to you"
        )
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart item updated successfully",
        data=updated_item
    )

@router.delete("/{item_id}", response_model=APIResponse[None])
def remove_item_from_cart(
    item_id: int,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Remove item from authenticated customer's cart"""
    deleted = crud_cart_item.delete_cart_item(db, item_id, current_customer.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found or doesn't belong to you"
        )
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Item removed from cart successfully",
        data=None
    )

@router.delete("/", response_model=APIResponse[None])
def clear_cart(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Clear all items from authenticated customer's cart"""
    cleared = crud_cart_item.clear_cart_items(db, current_customer.id)
    
    if not cleared:
        return APIResponse(
            error_code=1003,
            success=False,
            message="No items found in cart to clear",
            data=None
        )
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart cleared successfully",
        data=None
    )

@router.get("/book/{book_id}", response_model=APIResponse[CartItemOut])
def get_cart_item_by_book(
    book_id: int,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get specific cart item by book ID for authenticated customer"""
    item = crud_cart_item.get_cart_item_by_book(db, current_customer.id, book_id)
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found in your cart"
        )
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart item retrieved successfully",
        data=item
    )