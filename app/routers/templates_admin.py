from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import SessionLocal
from app.models.template import Template
from app.models.client import Client
from app.utils.deps import require_admin

router = APIRouter(prefix="/admin/templates", tags=["Templates"])

class TemplateCreate(BaseModel):
    client_id: int
    template_name: str
    category: str
    language: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/list/{client_id}")
def list_templates(client_id: int, db: Session = Depends(get_db), user = Depends(require_admin)):
    templates = db.query(Template).filter(Template.client_id == client_id).all()
    return {"templates": templates}

@router.post("/add")
def add_template(data: TemplateCreate, db: Session = Depends(get_db), user = Depends(require_admin)):

    client = db.query(Client).filter(Client.id == data.client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    tpl = Template(
        client_id=data.client_id,
        template_name=data.template_name,
        category=data.category,
        language=data.language
    )

    db.add(tpl)
    db.commit()
    db.refresh(tpl)

    return {"message": "Template added", "template": tpl}
