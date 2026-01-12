from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime


from app.database import SessionLocal
from app.models.message import Message
from app.utils.deps import require_admin
from app.models.whatsapp_account import WhatsAppAccount
from app.models.message import Message

router = APIRouter(prefix="/admin/messages", tags=["Messages"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/by-account/{account_id}")
def get_messages_for_account(account_id: int, db: Session = Depends(get_db), user = Depends(require_admin)):
    messages = db.query(Message).filter(Message.whatsapp_account_id == account_id).order_by(Message.created_at.desc()).all()
    return {"messages": messages}

#message creation 
class MessageCreate(BaseModel):
    account_id: int
    content: str
    direction: str   # "incoming" or "outgoing"


@router.post("/create")
def create_message(data: MessageCreate, db: Session = Depends(get_db), user = Depends(require_admin)):

    account = db.query(WhatsAppAccount).filter(WhatsAppAccount.id == data.account_id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    if data.direction not in ["incoming", "outgoing"]:
        raise HTTPException(status_code=400, detail="Invalid direction")

    msg = Message(
        whatsapp_account_id=data.account_id,
        content=data.content,
        direction=data.direction,
        created_at=datetime.utcnow(),
        delivered=(data.direction == "outgoing")
    )

    db.add(msg)
    db.commit()
    db.refresh(msg)

    return {"message": "Message recorded", "record": msg}
