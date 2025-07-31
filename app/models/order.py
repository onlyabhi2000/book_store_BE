from sqlalchemy import Column, Integer, ForeignKey, Enum, Float
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class PaymentStatusEnum(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"

class Order(Base):
    __tablename__ = "order"

    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customer.id"))
    total_price = Column(Float, nullable=False)
    payment_status = Column(Enum(PaymentStatusEnum), nullable=False)

    customer = relationship("Customer")
