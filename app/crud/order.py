from sqlalchemy.orm import Session, joinedload
from app.models.order import Order , PaymentStatusEnum
from app.models.order_item import OrderItem
from app.models.book import Book
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.schemas.order import OrderCreate, OrderItemCreate, CartToOrderCreate, OrderUpdate
from typing import List, Optional, Tuple
from fastapi import HTTPException, status

def check_book_availability(db: Session, book_id: int, required_quantity: int) -> Tuple[bool, Optional[Book]]:
    """Check if book is available with required quantity"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        return False, None
    if book.stock < required_quantity:
        return False, book
    return True, book

def calculate_order_total(db: Session, items: List[OrderItemCreate]) -> float:
    """Calculate total price for order items"""
    total = 0.0
    for item in items:
        book = db.query(Book).filter(Book.id == item.book_id).first()
        if book:
            total += book.price * item.quantity
    return total

def create_order_direct(db: Session, customer_id: int, order_data: OrderCreate) -> Order:
    """Create order directly (without cart)"""
    # Check availability for all items first
    unavailable_books = []
    
    for item in order_data.items:
        is_available, book = check_book_availability(db, item.book_id, item.quantity)
        if not is_available:
            if book:
                unavailable_books.append(f"Book '{book.name}' - Required: {item.quantity}, Available: {book.stock}")
            else:
                unavailable_books.append(f"Book ID {item.book_id} not found")
    
    if unavailable_books:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient stock or book not found: {', '.join(unavailable_books)}"
        )
    
    # Calculate total
    total_price = calculate_order_total(db, order_data.items)
    
    # Create order
    db_order = Order(
        customer_id=customer_id,
        total_price=total_price,
        payment_status=PaymentStatusEnum.pending
    )
    db.add(db_order)
    db.flush()  # Get order ID without committing
    
    # Create order items
    for item in order_data.items:
        order_item = OrderItem(
            order_id=db_order.id,
            book_id=item.book_id,
            quantity=item.quantity
        )
        db.add(order_item)
    
    db.commit()
    db.refresh(db_order)
    return db_order

def create_order_from_cart(db: Session, customer_id: int, order_data: CartToOrderCreate) -> Order:
    """Create order from customer's cart"""
    # Get customer's cart with items
    cart = db.query(Cart).filter(Cart.customer_id == customer_id).first()
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found for customer"
        )
    
    cart_items = db.query(CartItem).filter(CartItem.cart_id == cart.id).all()
    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty"
        )
    
    # Check availability for all cart items
    unavailable_books = []
    total_price = 0.0
    
    for cart_item in cart_items:
        is_available, book = check_book_availability(db, cart_item.book_id, cart_item.quantity)
        if not is_available:
            if book:
                unavailable_books.append(f"Book '{book.name}' - Required: {cart_item.quantity}, Available: {book.stock}")
            else:
                unavailable_books.append(f"Book ID {cart_item.book_id} not found")
        else:
            total_price += book.price * cart_item.quantity
    
    if unavailable_books:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient stock or book not found: {', '.join(unavailable_books)}"
        )
    
    # Create order
    db_order = Order(
        customer_id=customer_id,
        total_price=total_price,
        payment_status=PaymentStatusEnum.pending
    )
    db.add(db_order)
    db.flush()
    
    # Create order items from cart items
    for cart_item in cart_items:
        order_item = OrderItem(
            order_id=db_order.id,
            book_id=cart_item.book_id,
            quantity=cart_item.quantity
        )
        db.add(order_item)
    
    db.commit()
    db.refresh(db_order)
    return db_order

def get_order_by_id(db: Session, order_id: int, customer_id: Optional[int] = None) -> Optional[Order]:
    """Get order by ID, optionally filtered by customer"""
    query = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.book),
        joinedload(Order.customer)
    ).filter(Order.id == order_id)
    
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    
    return query.first()

def get_customer_orders(db: Session, customer_id: int, skip: int = 0, limit: int = 10) -> List[Order]:
    """Get orders for a customer"""
    return db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.book),
        joinedload(Order.customer)
    ).filter(Order.customer_id == customer_id).offset(skip).limit(limit).all()

def update_order_payment_status(db: Session, order_id: int, payment_status: PaymentStatusEnum) -> Optional[Order]:
    """Update order payment status and handle stock reduction if payment completed"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return None
    
    # If payment is being marked as completed, reduce stock
    if payment_status == PaymentStatusEnum.completed and order.payment_status != PaymentStatusEnum.completed:
        order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
        
        # Check stock availability again before reducing
        for order_item in order_items:
            book = db.query(Book).filter(Book.id == order_item.book_id).first()
            if not book or book.stock < order_item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Insufficient stock for book ID {order_item.book_id}"
                )
        
        # Reduce stock for all items
        for order_item in order_items:
            book = db.query(Book).filter(Book.id == order_item.book_id).first()
            book.stock -= order_item.quantity
    
    order.payment_status = payment_status
    db.commit()
    db.refresh(order)
    return order

def delete_order(db: Session, order_id: int, customer_id: Optional[int] = None) -> bool:
    """Delete order (only if payment is pending)"""
    query = db.query(Order).filter(Order.id == order_id)
    
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    
    order = query.first()
    if not order:
        return False
    
    if order.payment_status != PaymentStatusEnum.pending:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete order with non-pending payment status"
        )
    
    db.delete(order)
    db.commit()
    return True