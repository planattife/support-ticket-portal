from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints, Field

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

class TicketListQuery(BaseModel):
    status: TicketStatus | None = None
    category: TicketCategory | None = None
    priority: TicketPriority | None = None
    sort_by: Literal["created_at", "priority"] = "created_at"
    sort_order: Literal["asc", "desc"] = "desc"
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=50)

class TicketStatusHistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: TicketStatus
    changed_at: datetime
    changed_by_user_id: int

class TicketDetailResponse(TicketResponse):
    status_history: list[TicketStatusHistoryItem]

class TicketStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: TicketStatus

class TicketStatusResponse(BaseModel):
    id: int
    status: TicketStatus
    updated_at: datetime

class TicketPage(BaseModel):
    items: list[TicketListItem]
    page: int
    page_size: int
    total: int