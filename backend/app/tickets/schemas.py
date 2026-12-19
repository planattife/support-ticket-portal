from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from .enums import TicketPriority, TicketCategory, TicketStatus

class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)]
    category: TicketCategory
    priority: TicketPriority

class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    category: TicketCategory
    priority: TicketPriority
    status: TicketStatus
    created_by_user_id: int
    created_at: datetime
    updated_at: datetime

class TicketListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: TicketCategory
    priority: TicketPriority
    status: TicketStatus
    created_by_user_id: int
    created_at: datetime
    updated_at: datetime