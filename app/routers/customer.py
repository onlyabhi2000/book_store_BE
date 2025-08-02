from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from app.schemas.response import APIResponse
from app.crud import customer as crud
from app.core.deps import get_db

router = APIRouter(prefix="/customer", tags=["Customer"])


@router.post("/create", response_model=APIResponse[CustomerResponse])
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    created_customer = crud.create_customer(db, customer)
    return APIResponse(
        error_code=0,
        success=True,
        status_code=201,
        message="Customer created successfully",
        data=created_customer
    )


@router.put("/update/{customer_id}", response_model=APIResponse[CustomerResponse])
def update_customer(customer_id: int, customer: CustomerUpdate, db: Session = Depends(get_db)):
    updated_customer = crud.update_customer(db, customer_id, customer)
    return APIResponse(
        error_code=0,
        success=True,
        message="Customer updated successfully",
        data=updated_customer
    )


@router.delete("/delete/{customer_id}", response_model=APIResponse[dict])
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    crud.delete_customer(db, customer_id)
    return APIResponse(
        error_code=0,
        success=True,
        message="Customer deleted successfully",
        data={"customer_id": customer_id}
    )



@router.get("/list", response_model=APIResponse[list[CustomerResponse]])
def list_customers(db: Session = Depends(get_db)):
    customers = crud.get_customers(db)
    return APIResponse(
        error_code=0,
        success=True,
        message="Customers retrieved successfully",
        data=customers
    )
