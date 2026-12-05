import structlog
from fastapi import HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings
from app.repositories.postgres_patients import PostgresPatientsRepository
from app.services.token import read_token
from app.repositories.postgres_slots import PostgresSlotRepository
from app.services.timetable import SLOTS


logger = structlog.get_logger()
bearer = HTTPBearer(auto_error=False)


def get_patients_repo() -> PostgresPatientsRepository:
    return PostgresPatientsRepository(settings.database_url)


def current_patient(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), ) -> int:
    if credentials is None:
        raise HTTPException(status_code=401, detail="No token")
    try:
        return read_token(credentials.credentials)
    except ValueError as e:
        logger.warning("refused_token", reason=str(e))
        raise HTTPException(status_code=401, detail="Invalid or expired token") from e


 
def get_slots_repo() -> PostgresSlotRepository:
    return PostgresSlotRepository(settings.database_url, SLOTS)
