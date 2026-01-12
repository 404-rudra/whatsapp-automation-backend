from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)

    whatsapp_account_id = Column(Integer, ForeignKey("whatsapp_accounts.id"), nullable=False)
    whatsapp_account = relationship("WhatsAppAccount")

    direction = Column(String, nullable=False)   # "incoming" or "outgoing"
    content = Column(Text, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    delivered = Column(Boolean, default=False)
