# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session
# from app.schemas.cart import CartCreate, CartOut
# from app.schemas.response import APIResponse
# from app.crud import cart as crud_cart
# from app.core.deps import get_db
# from fastapi import status, Response

# router = APIRouter(prefix="/cart" , tags=["Cart"])


# @router.post("/", response_model=APIResponse[CartOut])
# def create_cart(response: Response, cart: CartCreate, db: Session = Depends(get_db)):
#     db_cart = crud_cart.get_cart_by_customer(db, cart.customer_id)
    
#     if db_cart:
#         response.status_code = status.HTTP_409_CONFLICT
#         return APIResponse(
#             error_code=1001,
#             success=False,
#             message="Cart already exists",
#             data=db_cart
#         )

#     new_cart = crud_cart.create_cart(db, cart)
#     response.status_code = status.HTTP_201_CREATED
#     return APIResponse(
#         error_code=0,
#         success=True,
#         message="Cart created successfully",
#         data=new_cart
#     )



from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.cart import CartOut, CartResponse
from app.schemas.response import APIResponse
from app.crud import cart as crud_cart
from app.core.customer_deps import get_db, get_current_customer
from app.models.customer import Customer

router = APIRouter(prefix="/cart", tags=["Cart"])

@router.post("/", response_model=APIResponse[CartOut], status_code=status.HTTP_201_CREATED)
def create_cart(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Create a cart for the authenticated customer"""
    # Check if cart already exists
    existing_cart = crud_cart.get_cart_by_customer(db, current_customer.id)
    
    if existing_cart:
        return APIResponse(
            error_code=1001,
            success=False,
            message="Cart already exists for this customer",
            data=existing_cart
        )
    
    # Create new cart
    new_cart = crud_cart.create_cart(db, current_customer.id)
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart created successfully",
        data=new_cart
    )

@router.get("/", response_model=APIResponse[CartOut])
def get_my_cart(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get the authenticated customer's cart"""
    cart = crud_cart.get_cart_by_customer(db, current_customer.id)
    
    if not cart:
        return APIResponse(
            error_code=1002,
            success=False,
            message="Cart not found for this customer",
            data=None
        )
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart retrieved successfully",
        data=cart
    )

@router.get("/or-create", response_model=APIResponse[CartOut])
def get_or_create_cart(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get existing cart or create new one for authenticated customer"""
    cart = crud_cart.get_or_create_cart(db, current_customer.id)
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart retrieved/created successfully",
        data=cart
    )

@router.delete("/", response_model=APIResponse[None])
def delete_my_cart(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Delete the authenticated customer's cart"""
    deleted = crud_cart.delete_cart(db, current_customer.id)
    
    if not deleted:
        return APIResponse(
            error_code=1002,
            success=False,
            message="Cart not found for this customer",
            data=None
        )
    
    return APIResponse(
        error_code=0,
        success=True,
        message="Cart deleted successfully",
        data=None
    )