from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas.cart import CartCreate, CartOut
from app.schemas.response import APIResponse
from app.crud import cart as crud_cart
from app.core.deps import get_db

router = APIRouter(prefix="/cart" , tags=["Cart"])

@router.post("/", response_model=APIResponse[CartOut])
def create_cart(cart: CartCreate, db: Session = Depends(get_db)):
    db_cart = crud_cart.get_cart_by_customer(db, cart.customer_id)
    if db_cart:
        return APIResponse(
            error_code=0,
            success=True,
            message="Cart already exists",
            data=db_cart
        )
    new_cart = crud_cart.create_cart(db, cart)
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart created successfully",
        data=new_cart
    )

