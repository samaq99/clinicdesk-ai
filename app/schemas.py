from pydantic import BaseModel


class RegisterIn(BaseModel):
    full_name: str
    phone: str
    password: str


class LoginIn(BaseModel):
    phone: str
    password: str


class BookIn(BaseModel):
    slot_id: str

