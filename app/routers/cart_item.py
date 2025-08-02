from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.cart_item import CartItemCreate, CartItemOut, CartItemUpdate
from app.crud import cart_item as crud_cart_item
from app.core.deps import get_db
from app.schemas.response import APIResponse
from app.services.response_util import success_response

router = APIRouter(prefix="/cart-item" , tags=["CartItem"])


@router.post("/", response_model=APIResponse[CartItemOut])
def add_item(item: CartItemCreate, db: Session = Depends(get_db)):
    new_item = crud_cart_item.add_cart_item(db, item)
    return APIResponse(
        error_code=0,
        success=True,
        message="Item added to cart",
        data=new_item
    )

@router.delete("/{item_id}", response_model=APIResponse[None])
def delete_item(item_id: int, db: Session = Depends(get_db)):
    crud_cart_item.delete_cart_item(db, item_id)
    return APIResponse(
        error_code=0,
        success=True,
        message="Item removed from cart"
    )



@router.put("/{item_id}", response_model=APIResponse[CartItemOut])
def update_item(item_id: int, item: CartItemUpdate, db: Session = Depends(get_db)):
    updated = crud_cart_item.update_cart_item(db, item_id, item)
    if not updated:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    return success_response(updated, "Cart item updated successfully")

