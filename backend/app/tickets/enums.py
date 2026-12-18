from enum import IntEnum

class TicketStatus(IntEnum):
    OPEN = 1
    IN_PROGRESS = 2
    RESOLVED = 3
    CLOSED = 4

class TicketCategory(IntEnum):
    IT = 1
    FACILITIES = 2
    HR = 3

class TicketPriority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4