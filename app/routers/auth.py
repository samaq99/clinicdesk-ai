from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_patients_repo
from app.schemas import RegisterIn
from app.services.auth import register

router = APIRouter()


@router.post("/register", status_code=201)
def register_endpoint(body: RegisterIn, repo=Depends(get_patients_repo)) -> dict:
    try:
        patient_id = register(repo, body.full_name, body.phone, body.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return {"patient_id": patient_id}
