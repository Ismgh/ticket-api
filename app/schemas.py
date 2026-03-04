from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class TicketStatus(str, Enum):
    open = "open"
    stalled = "stalled"
    closed = "closed"

class TicketCreate(BaseModel):
    title: str = Field(
        ...,
        min_length=4,
        max_length=255,
        description="The title of the ticket",
        example="Login page not working"
        )
    description: str = Field(
        ...,
        min_length=4,
        max_length=2000,
        description="The description of the ticket",
        example=" Login page is not working as expected when user is not logged in"
        )

class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="The id of the ticket")
    title: str = Field(..., description="The title of the ticket")
    description: str = Field(..., description="The description of the ticket")
    status: TicketStatus = Field(..., description="The status of the ticket")
    created_at: datetime = Field(..., description="The date and time the ticket was created")

class TicketUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, min_length=1, max_length=2000)
    status: TicketStatus | None = None
