from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import SessionLocal
from app.models.auto_rule import AutoRule
from app.models.client import Client
from app.utils.deps import require_admin

router = APIRouter(prefix="/admin/automation", tags=["Automation"])


class RuleCreate(BaseModel):
    client_id: int
    keyword: str
    response: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/rule")
def create_rule(data: RuleCreate, db: Session = Depends(get_db), user = Depends(require_admin)):

    client = db.query(Client).filter(Client.id == data.client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    rule = AutoRule(
        client_id=data.client_id,
        keyword=data.keyword.lower(),
        response=data.response
    )

    db.add(rule)
    db.commit()
    db.refresh(rule)

    return {"message": "Rule created", "rule": rule}
