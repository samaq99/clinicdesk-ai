from fastapi import FastAPI, Depends, HTTPException, Header
from app.services.token import read_token

app = FastAPI()

def current_patient(authorization: str|None = Header(default=None)) -> int:
    if not authorization:
        raise HTTPException(status_code=401, detail="No token")
    try:
        return read_token(authorization.removeprefix("Bearer "))
    except ValueError as e:
        raise HTTPException(status_code=401, detail="Invalid or expired token") from e

@app.get("/me")
def me(patient_id: int = Depends(current_patient)) -> dict:
    return {"patient_id": patient_id}