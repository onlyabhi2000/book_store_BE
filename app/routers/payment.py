from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from app.schemas.payment import PaymentCreate, PaymentOut, PaymentUpdate
from app.schemas.response import APIResponse
from app.crud import payment as crud_payment
from app.core.customer_deps import get_db, get_current_customer
from app.models.customer import Customer

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/", response_model=PaymentOut, status_code=status.HTTP_201_CREATED)
def create_payment(
    payment_data: PaymentCreate,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Create a payment"""
    try:
        payment = crud_payment.create_payment(db, payment_data)
        return payment
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment"
        )

@router.get("/", response_model=List[PaymentOut])
def get_all_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all payments"""
    payments = crud_payment.get_all_payments(db, skip, limit)
    return payments

@router.get("/{payment_id}", response_model=PaymentOut)
def get_payment_details(
    payment_id: int,
    db: Session = Depends(get_db)
):
    """Get payment details"""
    payment = crud_payment.get_payment_by_id(db, payment_id)
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    return payment

@router.get("/order/{order_id}", response_model=List[PaymentOut])
def get_payments_by_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    """Get payments by order ID"""
    payments = crud_payment.get_payments_by_order_id(db, order_id)
    return payments

@router.patch("/{payment_id}", response_model=PaymentOut)
def update_payment(
    payment_id: int,
    payment_update: PaymentUpdate,
    db: Session = Depends(get_db)
):
    """Update payment"""
    updated_payment = crud_payment.update_payment(db, payment_id, payment_update)
    
    if not updated_payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    return updated_payment

