from fastapi import FastAPI, Depends, HTTPException, Header
from app.services.token import read_token
import structlog


app = FastAPI()


logger = structlog.get_logger()


def current_patient(authorization: str|None = Header(default=None)) -> int:
    if not authorization:
        raise HTTPException(status_code=401, detail="No token")
    try:
        return read_token(authorization.removeprefix("Bearer "))
    except ValueError as e:
        logger.warning("refused_token", reason=str(e))
        raise HTTPException(status_code=401, detail="Invalid or expired token") from e


@app.get("/me")
def me(patient_id: int = Depends(current_patient)) -> dict:
    return {"patient_id": patient_id}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
