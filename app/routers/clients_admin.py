import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import SessionLocal
from app.models.client import Client
from app.utils.deps import require_admin

router = APIRouter(prefix="/admin/clients", tags=["Clients"])

class ClientCreate(BaseModel):
    business_name: str
    phone_number: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/create")
def create_client(data: ClientCreate, db: Session = Depends(get_db), user = Depends(require_admin)):

    existing = db.query(Client).filter(Client.phone_number == data.phone_number).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Client with this phone already exists"
        )

    new_client = Client(
        business_name=data.business_name,
        phone_number=data.phone_number,
        is_active=True
    )

    db.add(new_client)
    db.commit()
    db.refresh(new_client)

    return {"message": "Client created", "client": new_client}
@router.post("/suspend/{client_id}")
def suspend_client(client_id: int, db: Session = Depends(get_db), user = Depends(require_admin)):
    client = db.query(Client).filter(Client.id == client_id).first()

    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    client.is_active = False
    db.commit()

    return {"message": "Client suspended"}

@router.post("/resume/{client_id}")
def resume_client(client_id: int, db: Session = Depends(get_db), user = Depends(require_admin)):
    client = db.query(Client).filter(Client.id == client_id).first()

    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    client.is_active = True
    db.commit()

    return {"message": "Client resumed"}

#key-generation
@router.post("/generate-key/{client_id}")
def generate_api_key(client_id: int, db: Session = Depends(get_db), user = Depends(require_admin)):

    client = db.query(Client).filter(Client.id == client_id).first()

    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    key = "whatsapp_" + secrets.token_hex(16)
    client.api_key = key
    db.commit()

    return {"api_key": key}

@router.get("/list")
def list_clients(db: Session = Depends(get_db), user = Depends(require_admin)):
    clients = db.query(Client).all()
    return {"clients": clients}
