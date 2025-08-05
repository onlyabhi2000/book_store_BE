from sqlalchemy.orm import Session, joinedload
from app.models.payment import Payment
from app.models.order import Order, PaymentStatusEnum
from app.schemas.payment import PaymentCreate, PaymentUpdate
from typing import List, Optional
from fastapi import HTTPException, status

def create_payment(db: Session, payment_data: PaymentCreate) -> Payment:
    """Create a new payment"""
    # Check if order exists
    order = db.query(Order).filter(Order.id == payment_data.order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Create payment
    db_payment = Payment(**payment_data.model_dump())
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment

def get_payment_by_id(db: Session, payment_id: int) -> Optional[Payment]:
    """Get payment by ID"""
    return db.query(Payment).options(joinedload(Payment.order)).filter(Payment.id == payment_id).first()

def get_payments_by_order_id(db: Session, order_id: int) -> List[Payment]:
    """Get all payments for an order"""
    return db.query(Payment).filter(Payment.order_id == order_id).all()

def get_all_payments(db: Session, skip: int = 0, limit: int = 10) -> List[Payment]:
    """Get all payments"""
    return db.query(Payment).options(joinedload(Payment.order)).offset(skip).limit(limit).all()

def update_payment(db: Session, payment_id: int, payment_update: PaymentUpdate) -> Optional[Payment]:
    """Update payment"""
    payment = get_payment_by_id(db, payment_id)
    if payment:
        for field, value in payment_update.model_dump(exclude_unset=True).items():
            setattr(payment, field, value)
        db.commit()
        db.refresh(payment)
        return payment
    return None

