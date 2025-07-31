from app.core.database import Base
from sqlalchemy import Column , Integer ,String , Float , ForeignKey ,DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

class Book(Base):
    __tablename__="book"

    id = Column(Integer , primary_key=True)
    name = Column(String(50), nullable=True)
    author = Column(String(50),nullable=True)
    description = Column(String(100))
    price = Column(Float , nullable=False)
    stock = Column(Integer , nullable=False)
    added_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    store_id = Column(Integer, ForeignKey("bookstore.id"))
    store = relationship("BookStore", backref="books")

