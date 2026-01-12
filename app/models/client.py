from sqlalchemy import Column, Integer, String, Boolean
from app.database import Base

class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    business_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)

    api_key = Column(String, unique=True, index=True, nullable=True)
