from app.core.database import Base

from sqlalchemy import Column , Integer , String

class BookStore(Base):
    __tablename__ = "bookstore"

    id = Column(Integer , primary_key=True)
    name = Column(String(50) , nullable= False)
    address = Column(String(100),  nullable= False)