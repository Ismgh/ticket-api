from sqlalchemy.orm import Session

from app.models import Ticket
from app.schemas import TicketCreate, TicketStatus, TicketUpdate


def create_ticket(db: Session, payload: TicketCreate) -> Ticket:
    ticket = Ticket(
        title=payload.title,
        description=payload.description,
        status=TicketStatus.open,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

def get_ticket(db: Session, ticket_id: int) -> Ticket | None:
    return db.query(Ticket).filter(Ticket.id == ticket_id).first()


def get_tickets(db: Session, skip: int = 0, limit: int = 100) -> list[Ticket]:
    return db.query(Ticket).offset(skip).limit(limit).all()

def update_ticket(db: Session, ticket: Ticket, payload: TicketUpdate) -> Ticket:
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)
    db.commit()
    db.refresh(ticket)
    return ticket

def close_ticket(db: Session, ticket: Ticket) -> Ticket:
    ticket.status = TicketStatus.closed
    db.commit()
    db.refresh(ticket)
    return ticket
