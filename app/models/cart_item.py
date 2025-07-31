from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class CartItem(Base):
    __tablename__ = "cart_item"

    id = Column(Integer, primary_key=True)
    cart_id = Column(Integer, ForeignKey("cart.id"))
    book_id = Column(Integer, ForeignKey("book.id"))
    quantity = Column(Integer, nullable=False)

    cart = relationship("Cart", backref="items")
    book = relationship("Book")
