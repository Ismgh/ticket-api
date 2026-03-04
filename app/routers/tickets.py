from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import TicketCreate, TicketResponse

router = APIRouter(prefix="/tickets", tags=["tickets"])

@router.post(
    "/",
    summary="Create a new ticket",
    status_code=status.HTTP_201_CREATED,
)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)) -> TicketResponse:
    return crud.create_ticket(db, payload)