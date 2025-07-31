from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class OrderItem(Base):
    __tablename__ = "order_item"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("order.id"))
    book_id = Column(Integer, ForeignKey("book.id"))
    quantity = Column(Integer, nullable=False)

    order = relationship("Order", backref="items")
    book = relationship("Book")
