from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)

    whatsapp_account_id = Column(Integer, ForeignKey("whatsapp_accounts.id"), nullable=False)
    whatsapp_account = relationship("WhatsAppAccount")

    template_id = Column(Integer, ForeignKey("templates.id"), nullable=False)
    template = relationship("Template")

    send_at = Column(DateTime, nullable=False)
    sent = Column(Boolean, default=False)
