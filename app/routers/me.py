from fastapi import APIRouter, Depends

from app.dependencies import current_patient

router = APIRouter()


@router.get("/me")
def me(patient_id: int = Depends(current_patient)) -> dict:
    return {"patient_id": patient_id}
