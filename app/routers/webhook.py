#single route for automation stuff (maybe idk ...)
from fastapi import Header
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from app.database import SessionLocal
from app.models.whatsapp_account import WhatsAppAccount
from app.models.message import Message
from app.models.auto_rule import AutoRule
from app.models.client import Client

router = APIRouter(prefix="/webhook", tags=["Webhook"])

class IncomingWebhook(BaseModel):
    phone_number: str      # number receiving the message
    content: str           # message text from user


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/incoming")
def incoming_message(
    data: IncomingWebhook,
    x_api_key: str = Header(None),
    db: Session = Depends(get_db)
):
    client = db.query(Client).filter(Client.api_key == x_api_key).first()

    if not client:
        raise HTTPException(status_code=401, detail="Invalid API key")

    account = db.query(WhatsAppAccount).filter(
        WhatsAppAccount.phone_number == data.phone_number,
        WhatsAppAccount.client_id == client.id
    ).first()

    if not account:
        raise HTTPException(status_code=404, detail="No matching WhatsApp account")

    incoming = Message(
        whatsapp_account_id=account.id,
        content=data.content,
        direction="incoming"
    )
    db.add(incoming)

    rules = db.query(AutoRule).filter(
        AutoRule.client_id == client.id
    ).all()

    reply_text = None
    incoming_text = data.content.lower()

    for rule in rules:
        if rule.keyword in incoming_text:
            reply_text = rule.response
            break

    if reply_text:
        outgoing = Message(
            whatsapp_account_id=account.id,
            content=reply_text,
            direction="outgoing",
            delivered=True
        )
        db.add(outgoing)

    db.commit()

    return {"message": "Processed"}
