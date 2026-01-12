from fastapi import FastAPI, Depends
from app.database import Base, engine
from app.models.user import User 
from app.models.role import Role 
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.role import Role
from app.routers.auth_admin_setup import router as setup_router
from app.routers.auth_login import router as auth_router
from app.utils.deps import require_admin
from app.models.client import Client
from app.routers.clients_admin import router as clients_router
from app.models.whatsapp_account import WhatsAppAccount
from app.routers.whatsapp_admin import router as whatsapp_router
from app.models.message import Message
from app.routers.messages_admin import router as message_router
from app.routers.webhook import router as  webhook_router
from app.models.auto_rule import AutoRule
from app.routers.automation_admin import router as automation_router
from app.models.template import Template 
from app.routers.templates_admin import router as templates_router
from app.models.reminder import Reminder
from app.routers.reminders_admin import router as reminders_router
from apscheduler.schedulers.background import BackgroundScheduler
from app.services.reminder_worker import process_reminders


def seed_roles():
    db: Session = SessionLocal()

    default_roles = ["super_admin", "support_admin", "client", "agent"]

    for role_name in default_roles:
        existing = db.query(Role).filter(Role.name == role_name).first()
        if not existing:
            db.add(Role(name=role_name))

    db.commit()
    db.close()



app = FastAPI(title="WhatsApp Automation Dashboard Backend")

#reminder check
scheduler = BackgroundScheduler()
scheduler.add_job(process_reminders, "interval", seconds=30)
scheduler.start()

#regiesgterd routes
Base.metadata.create_all(bind=engine)
seed_roles()
app.include_router(setup_router)
app.include_router(auth_router)
app.include_router(clients_router)
app.include_router(whatsapp_router)
app.include_router(message_router)
app.include_router(webhook_router)
app.include_router(automation_router)
app.include_router(templates_router)
app.include_router(reminders_router)

@app.get("/admin/secret")
def admin_secret(user = Depends(require_admin)):
    return {"message": f"Welcome admin {user.email}"}

@app.get("/")
def root():
    return {"status": "running"}
