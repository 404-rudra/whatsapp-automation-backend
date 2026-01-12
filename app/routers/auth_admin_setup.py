from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.database import SessionLocal
from app.models.user import User
from app.models.role import Role

router = APIRouter(prefix="/setup", tags=["Setup"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AdminCreate(BaseModel):
    email: str
    password: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/create-super-admin")
def create_super_admin(data: AdminCreate, db: Session = Depends(get_db)):
    role = db.query(Role).filter(Role.name == "super_admin").first()

    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        return {"message": "User already exists"}

    hashed = pwd_context.hash(data.password)

    new_user = User(email=data.email, password_hash=hashed, role_id=role.id)
    db.add(new_user)
    db.commit()

    return {"message": "Super admin created"}
