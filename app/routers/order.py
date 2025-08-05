from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from app.schemas.order import OrderCreate, OrderOut, CartToOrderCreate, OrderUpdate
from app.schemas.response import APIResponse
from app.crud import order as crud_order
from app.core.customer_deps import get_db, get_current_customer  # Assuming these exist
from app.models.customer import Customer
from app.models.order import PaymentStatusEnum, Order

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/direct", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order_direct(
    order_data: OrderCreate,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Create order directly without cart"""
    try:
        order = crud_order.create_order_direct(db, current_customer.id, order_data)
        return order
    except HTTPException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.detail
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create order"
        )

@router.post("/from-cart", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order_from_cart(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Create order from customer's cart"""
    try:
        # Create empty CartToOrderCreate object since no fields needed
        order_data = CartToOrderCreate()
        order = crud_order.create_order_from_cart(db, current_customer.id, order_data)
        return order
    except HTTPException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.detail
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create order from cart"
        )

@router.get("/", response_model=List[OrderOut])
def get_my_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get customer's orders"""
    orders = crud_order.get_customer_orders(db, current_customer.id, skip, limit)
    return orders

@router.get("/{order_id}", response_model=OrderOut)
def get_order_details(
    order_id: int,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get specific order details"""
    order = crud_order.get_order_by_id(db, order_id, current_customer.id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return order

@router.patch("/{order_id}/payment-status", response_model=OrderOut)
def update_payment_status(
    order_id: int,
    payment_status: PaymentStatusEnum,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Update order payment status (for demo payment system)"""
    try:
        # First check if order belongs to customer
        existing_order = crud_order.get_order_by_id(db, order_id, current_customer.id)
        if not existing_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found"
            )
        
        updated_order = crud_order.update_order_payment_status(db, order_id, payment_status)
        return updated_order
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update payment status"
        )

@router.delete("/{order_id}", response_model=APIResponse[None])
def cancel_order(
    order_id: int,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Cancel order (only if payment is pending)"""
    try:
        deleted = crud_order.delete_order(db, order_id, current_customer.id)
        
        if not deleted:
            return APIResponse(
                error_code=1005,
                success=False,
                message="Order not found"
            )
        
        return APIResponse(
            error_code=0,
            success=True,
            message="Order cancelled successfully"
        )
    except HTTPException as e:
        return APIResponse(
            error_code=1008,
            success=False,
            message=e.detail
        )
    except Exception as e:
        return APIResponse(
            error_code=1009,
            success=False,
            message="Failed to cancel order"
        )

# Admin/Employee routes for order management
@router.get("/admin/all", response_model=List[OrderOut])
def get_all_orders_admin(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    # current_user: User = Depends(get_current_user),  # Assuming admin/employee auth
    db: Session = Depends(get_db)
):
    """Get all orders (admin/employee only)"""
    # Add admin/employee authentication check here
    orders = db.query(Order).offset(skip).limit(limit).all()
    return orders

@router.patch("/admin/{order_id}/payment-status", response_model=OrderOut)
def admin_update_payment_status(
    order_id: int,
    payment_status: PaymentStatusEnum,
    # current_user: User = Depends(get_current_user),  # Admin/employee auth
    db: Session = Depends(get_db)
):
    """Admin update order payment status"""
    try:
        updated_order = crud_order.update_order_payment_status(db, order_id, payment_status)
        
        if not updated_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found"
            )
        
        return updated_order
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update payment status"
        )