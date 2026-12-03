from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import current_patient, get_slots_repo
from app.schemas import BookIn
from app.services.booking import book_slot


router = APIRouter()


@router.get("/slots")
def slots_endpoint(repo=Depends(get_slots_repo)) -> dict:
    return {"slots": repo.list_free()}


@router.post("/book", status_code=201)
def book_endpoint(body: BookIn, patient_id: int = Depends(current_patient), repo=Depends(get_slots_repo)) -> dict:
    try:
        message = book_slot(repo, body.slot_id, patient_id)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    return {"message": message}

