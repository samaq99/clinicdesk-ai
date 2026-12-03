from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_patients_repo
from app.schemas import LoginIn, RegisterIn
from app.services.auth import login, register
from app.services.token import make_token

router = APIRouter()


@router.post("/register", status_code=201)
def register_endpoint(body: RegisterIn, repo=Depends(get_patients_repo)) -> dict:
    try:
        patient_id = register(repo, body.full_name, body.phone, body.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return {"patient_id": patient_id}


@router.post("/login")
def login_endpoint(body: LoginIn, repo=Depends(get_patients_repo)) -> dict:
    try:
        patient_id = login(repo, body.phone, body.password)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e)) from e
    return {"access_token": make_token(patient_id), "token_type": "bearer"}

