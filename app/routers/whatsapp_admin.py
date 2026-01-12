from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import SessionLocal
from app.models.whatsapp_account import WhatsAppAccount
from app.models.client import Client
from app.utils.deps import require_admin

router = APIRouter(prefix="/admin/whatsapp", tags=["WhatsApp"])

class WhatsAppCreate(BaseModel):
    phone_number: str
    client_id: int


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#connecting a number to a client 
@router.post("/connect")
def connect_whatsapp(data: WhatsAppCreate, db: Session = Depends(get_db), user = Depends(require_admin)):

    client = db.query(Client).filter(Client.id == data.client_id).first()

    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    existing = db.query(WhatsAppAccount).filter(
        WhatsAppAccount.phone_number == data.phone_number
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Phone already linked")

    account = WhatsAppAccount(
        phone_number=data.phone_number,
        client_id=data.client_id,
        is_active=True
    )

#manual deactivation    
@router.post("/deactivate/{account_id}")
def deactivate_whatsapp(account_id: int, db: Session = Depends(get_db), user = Depends(require_admin)):

    account = db.query(WhatsAppAccount).filter(WhatsAppAccount.id == account_id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    account.is_active = False
    db.commit()

    return {"message": "WhatsApp account deactivated"}
#manual activation
@router.post("/activate/{account_id}")
def activate_whatsapp(account_id: int, db: Session = Depends(get_db), user = Depends(require_admin)):

    account = db.query(WhatsAppAccount).filter(WhatsAppAccount.id == account_id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    account.is_active = True
    db.commit()

    return {"message": "WhatsApp account activated"}

#Whatsapp user list 
@router.get("/list")
def list_whatsapp_accounts(db: Session = Depends(get_db), user = Depends(require_admin)):
    accounts = db.query(WhatsAppAccount).all()
    return {"accounts": accounts}

    db.add(account)
    db.commit()
    db.refresh(account)

    return {"message": "WhatsApp account connected", "account": account}
