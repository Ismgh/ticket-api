from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.schemas import TicketStatus


class Ticket(Base):
    __tablename__ = "tickets"

    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    title : Mapped[str] = mapped_column(String(255), nullable=False)
    description : Mapped[str] = mapped_column(String(2000), nullable=False)
    status : Mapped[str] = mapped_column(
        Enum(TicketStatus),
        nullable=False,
        default=TicketStatus.open
    )
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
