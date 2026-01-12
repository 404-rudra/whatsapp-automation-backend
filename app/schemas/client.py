
from pydantic import BaseModel

class ClientBase(BaseModel):
    name: str
    phone: str

class ClientCreate(ClientBase):
    pass

class ClientUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    is_active: bool | None = None

class ClientOut(ClientBase):
    id: int
    is_active: bool

    class Config:
        orm_mode = True
