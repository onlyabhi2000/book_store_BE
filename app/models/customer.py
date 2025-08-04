from app.core.database import Base
from sqlalchemy import  String , Integer , Column



class Customer(Base):
    __tablename__ = 'customer'

    id = Column(Integer , primary_key=True)
    name = Column(String(50), nullable=False)
    email = Column(String(50))
    phone = Column(String(13) , nullable= False)
    address = Column(String(100))
    password = Column(String(100), nullable=False)



