from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class AutoRule(Base):
    __tablename__ = "auto_rules"

    id = Column(Integer, primary_key=True, index=True)

    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    client = relationship("Client")

    keyword = Column(String, nullable=False)
    response = Column(String, nullable=False)
