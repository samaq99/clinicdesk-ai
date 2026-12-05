from pydantic import BaseModel, Field


class RegisterIn(BaseModel):
    full_name: str
    phone: str
    password: str


class LoginIn(BaseModel):
    phone: str
    password: str


class BookIn(BaseModel):
    slot_id: str


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=500)
