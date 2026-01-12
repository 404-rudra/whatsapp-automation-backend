from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Template(Base):
    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, index=True)

    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    client = relationship("Client")

    template_name = Column(String, nullable=False)
    category = Column(String, nullable=False)   # marketing, utility, auth
    language = Column(String, nullable=False)
