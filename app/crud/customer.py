# from sqlalchemy.orm import Session
# from app.models.customer import Customer
# from app.schemas.customer import CustomerCreate , CustomerUpdate , CustomerResponse
# from fastapi import HTTPException

# def create_customer(db : Session ,customer : CustomerCreate):
#     db_customer = Customer(**customer.model_dump())
#     db.add(db_customer)
#     db.commit()
#     db.refresh(db_customer)
#     return db_customer

# def update_customer(db: Session, customer_id: int, customer: CustomerUpdate):
#     db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
#     if not db_customer:
#         raise HTTPException(status_code=404, detail="Customer not found")

#     update_data = customer.model_dump(exclude_unset=True)

#     for field, value in update_data.items():
#         setattr(db_customer, field, value)

#     db.commit()
#     db.refresh(db_customer)
#     return db_customer


# def get_customers(db: Session):
#     return db.query(Customer).all()

# def delete_customer(db: Session, customer_id: int):
#     db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
#     if not db_customer:
#         raise HTTPException(status_code=404, detail="Customer not found")

#     db.delete(db_customer)
#     db.commit()
#     return {"message": "Customer deleted successfully"}


from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.schemas.customer import CustomerRegister, CustomerUpdate
from app.core.security import hash_password, verify_password
from typing import Optional

def create_customer(db: Session, customer: CustomerRegister) -> Customer:
    """Create a new customer"""
    hashed_password = hash_password(customer.password)
    db_customer = Customer(
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        address=customer.address,
        password=hashed_password
    )
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer

def get_customer_by_id(db: Session, customer_id: int) -> Optional[Customer]:
    """Get customer by ID"""
    return db.query(Customer).filter(Customer.id == customer_id).first()

def get_customer_by_email(db: Session, email: str) -> Optional[Customer]:
    """Get customer by email"""
    return db.query(Customer).filter(Customer.email == email).first()

def authenticate_customer(db: Session, email: str, password: str) -> Optional[Customer]:
    """Authenticate customer with email and password"""
    customer = get_customer_by_email(db, email)
    if not customer:
        return None
    if not verify_password(password, customer.password):
        return None
    return customer

def update_customer(db: Session, customer_id: int, customer_update: CustomerUpdate) -> Optional[Customer]:
    """Update customer information"""
    db_customer = get_customer_by_id(db, customer_id)
    if not db_customer:
        return None
    
    update_data = customer_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_customer, field, value)
    
    db.commit()
    db.refresh(db_customer)
    return db_customer