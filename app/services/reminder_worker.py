#background scheduler
from datetime import datetime
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.reminder import Reminder
from app.models.template import Template
from app.models.whatsapp_account import WhatsAppAccount

def process_reminders():
    db: Session = SessionLocal()

    try:
        now = datetime.utcnow()

        reminders = db.query(Reminder).filter(
            Reminder.send_at <= now,
            Reminder.sent == False
        ).all()

        for reminder in reminders:
            account = db.query(WhatsAppAccount).filter(
                WhatsAppAccount.id == reminder.whatsapp_account_id
            ).first()

            template = db.query(Template).filter(
                Template.id == reminder.template_id
            ).first()

            # For now we just log sending
            print(f"[SEND] Template {template.template_name} → {account.phone_number}")

            reminder.sent = True
            db.add(reminder)

        db.commit()
    finally:
        db.close()
