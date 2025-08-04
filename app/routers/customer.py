# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session

# from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
# from app.schemas.response import APIResponse
# from app.crud import customer as crud
# from app.core.deps import get_db

# router = APIRouter(prefix="/customer", tags=["Customer"])


# @router.post("/create", response_model=APIResponse[CustomerResponse])
# def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
#     created_customer = crud.create_customer(db, customer)
#     return APIResponse(
#         error_code=0,
#         success=True,
#         status_code=201,
#         message="Customer created successfully",
#         data=created_customer
#     )


# @router.put("/update/{customer_id}", response_model=APIResponse[CustomerResponse])
# def update_customer(customer_id: int, customer: CustomerUpdate, db: Session = Depends(get_db)):
#     updated_customer = crud.update_customer(db, customer_id, customer)
#     return APIResponse(
#         error_code=0,
#         success=True,
#         message="Customer updated successfully",
#         data=updated_customer
#     )


# @router.delete("/delete/{customer_id}", response_model=APIResponse[dict])
# def delete_customer(customer_id: int, db: Session = Depends(get_db)):
#     crud.delete_customer(db, customer_id)
#     return APIResponse(
#         error_code=0,
#         success=True,
#         message="Customer deleted successfully",
#         data={"customer_id": customer_id}
#     )



# @router.get("/list", response_model=APIResponse[list[CustomerResponse]])
# def list_customers(db: Session = Depends(get_db)):
#     customers = crud.get_customers(db)
#     return APIResponse(
#         error_code=0,
#         success=True,
#         message="Customers retrieved successfully",
#         data=customers
#     )


from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List

from app.core.customer_deps import get_db, get_current_customer
from app.schemas.customer import CustomerRegister, CustomerOut, CustomerLogin, CustomerUpdate
from app.schemas.auth import Token
from app.crud.customer import (
    create_customer, 
    get_customer_by_email, 
    authenticate_customer,
    update_customer
)
from app.core.security import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from app.models.customer import Customer

router = APIRouter(prefix="/customers", tags=["Customer Management"])

@router.post("/register", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def register_customer(customer: CustomerRegister, db: Session = Depends(get_db)):
    """Register a new customer"""
    # Check if customer already exists
    db_customer = get_customer_by_email(db, email=customer.email)
    if db_customer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new customer
    new_customer = create_customer(db=db, customer=customer)
    return new_customer

@router.post("/login", response_model=Token)
def login_customer(customer_credentials: CustomerLogin, db: Session = Depends(get_db)):
    """Login customer and return access token"""
    customer = authenticate_customer(db, customer_credentials.email, customer_credentials.password)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(customer.id)}, 
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=CustomerOut)
def get_customer_profile(current_customer: Customer = Depends(get_current_customer)):
    """Get logged-in customer's profile"""
    return current_customer

@router.put("/update", response_model=CustomerOut)
def update_customer_profile(
    customer_update: CustomerUpdate,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Update customer profile/delivery details"""
    updated_customer = update_customer(db, current_customer.id, customer_update)
    if not updated_customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    return updated_customer

@router.get("/orders")
def get_customer_orders(current_customer: Customer = Depends(get_current_customer)):
    """View past orders (order history)"""
    # TODO: Implement order history retrieval
    # This will depend on your Order model and relationships
    # For now, returning a placeholder response
    return {
        "message": "Order history endpoint - to be implemented",
        "customer_id": current_customer.id,
        "orders": []
    }