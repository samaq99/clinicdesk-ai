from pwdlib import PasswordHash
from app.repositories.postgres_patients import PostgresPatientsRepository

password_hash = PasswordHash.recommended()


def register(repo: PostgresPatientsRepository, full_name: str, phone: str, password: str) -> int:
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters")
    return repo.add_patient(full_name, phone, password_hash.hash(password))


def login(repo: PostgresPatientsRepository, phone: str, password: str) -> int:
    row = repo.get_by_phone(phone)
    if row is None or not password_hash.verify(password, row[2]):
        raise ValueError("Wrong phone or password")
    return row[0]