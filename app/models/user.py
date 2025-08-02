from app.core.database import Base
import enum

from sqlalchemy import Column , Integer , String , Boolean , Enum

class RoleEnum(str , enum.Enum):
    admin = 'admin'
    employee = 'employee'

class User(Base):
    __tablename__= "user"

    id = Column(Integer , primary_key= True , index= True)
    name = Column(String(50))
    email = Column(String(100),unique=True)
    password = Column(String(255), nullable=False)
    is_active = Column(Boolean , default= True)
    role = Column(Enum(RoleEnum),nullable= False)
    