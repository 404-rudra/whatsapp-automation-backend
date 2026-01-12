from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from app.database import SessionLocal
from app.models.reminder import Reminder
from app.models.whatsapp_account import WhatsAppAccount
from app.models.template import Template
from app.utils.deps import require_admin

router = APIRouter(prefix="/admin/reminders", tags=["Reminders"])

class ReminderCreate(BaseModel):
    account_id: int
    template_id: int
    send_at: datetime


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/schedule")
def schedule_reminder(data: ReminderCreate, db: Session = Depends(get_db), user = Depends(require_admin)):

    account = db.query(WhatsAppAccount).filter(WhatsAppAccount.id == data.account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="WhatsApp account not found")

    template = db.query(Template).filter(Template.id == data.template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    reminder = Reminder(
        whatsapp_account_id=data.account_id,
        template_id=data.template_id,
        send_at=data.send_at
    )

    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    return {"message": "Reminder scheduled", "reminder": reminder}
