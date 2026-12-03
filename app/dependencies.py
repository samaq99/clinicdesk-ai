import structlog
from fastapi import Header, HTTPException

from app.config import settings
from app.repositories.postgres_patients import PostgresPatientsRepository
from app.services.token import read_token
from app.repositories.postgres_slots import PostgresSlotRepository
from app.services.timetable import SLOTS


logger = structlog.get_logger()


def get_patients_repo() -> PostgresPatientsRepository:
    return PostgresPatientsRepository(settings.database_url)


def current_patient(authorization: str | None = Header(default=None)) -> int:
    if not authorization:
        raise HTTPException(status_code=401, detail="No token")
    try:
        return read_token(authorization.removeprefix("Bearer "))
    except ValueError as e:
        logger.warning("refused_token", reason=str(e))
        raise HTTPException(status_code=401, detail="Invalid or expired token") from e

 
def get_slots_repo() -> PostgresSlotRepository:
    return PostgresSlotRepository(settings.database_url, SLOTS)
