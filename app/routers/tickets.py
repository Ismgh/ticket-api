from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import TicketCreate, TicketResponse, TicketUpdate

router = APIRouter(prefix="/tickets", tags=["tickets"])

def _get_ticket_or_404(ticket_id: int, db: Session) -> object:
    ticket = crud.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket with id={ticket_id} not found.",
        )
    return ticket

@router.post(
    "/",
    summary="Create a new ticket",
    status_code=status.HTTP_201_CREATED,
)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)) -> TicketResponse:
    return crud.create_ticket(db, payload)

@router.get(
    "/",
    response_model=list[TicketResponse],
    summary="List all tickets",
)
def list_tickets(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_tickets(db, skip=skip, limit=limit)


@router.get(
    "/{ticket_id}",
    response_model=TicketResponse,
    summary="Get a single ticket by ID",
)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    return _get_ticket_or_404(ticket_id, db)

@router.put(
    "/{ticket_id}",
    response_model=TicketResponse,
    summary="Update a ticket (full or partial fields)",
)
def update_ticket(ticket_id: int, payload: TicketUpdate, db: Session = Depends(get_db)):
    ticket = _get_ticket_or_404(ticket_id, db)
    return crud.update_ticket(db, ticket, payload)

@router.patch(
    "/{ticket_id}/close",
    response_model=TicketResponse,
    summary="Close a ticket",
)
def close_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = _get_ticket_or_404(ticket_id, db)
    if ticket.status == "closed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ticket is already closed.",
        )
    return crud.close_ticket(db, ticket)
