from sqlalchemy import Column, Integer, String
from app.core.database import Base

class Log(Base):
    __tablename__ = "log"

    id = Column(Integer, primary_key=True)
    action = Column(String(255), nullable=False)
    performed_by = Column(String(100), nullable=False)
    timestamp = Column(String(50), nullable=False)
