from pydantic import BaseModel


class RegisterIn(BaseModel):
    full_name: str
    phone: str
    password: str
