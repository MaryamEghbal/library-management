from dataclasses import dataclass, field
from enum import Enum
from datetime import date, timedelta
from typing import List, Optional
import uuid

class AcademicTier(Enum):
    UNDERGRADUATE = "undergraduate"
    POSTGRADUATE = "postgraduate"
    RESEARCH_FELLOW = "research_fellow"
    FACULTY = "faculty"

class BookCopyStatus(Enum):
    AVAILABLE = "available"
    CHECKED_OUT = "checked_out"
    RESERVED = "reserved"

@dataclass
class BookCopy:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    barcode: str = ""
    status: BookCopyStatus = BookCopyStatus.AVAILABLE

@dataclass
class BookTitle:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    isbn: str = ""
    title: str = ""
    author: str = ""
    is_reference_only: bool = False
    copies: List[BookCopy] = field(default_factory=list)

@dataclass
class LibraryMember:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    full_name: str = ""
    email: str = ""
    tier: AcademicTier = AcademicTier.UNDERGRADUATE
    outstanding_fines: float = 0.0

    @property
    def max_allowed_books(self) -> int:
        if self.tier == AcademicTier.UNDERGRADUATE:
            return 3
        elif self.tier == AcademicTier.POSTGRADUATE:
            return 6
        elif self.tier == AcademicTier.RESEARCH_FELLOW:
            return 8
        return 12

    @property
    def loan_duration_days(self) -> int:
        if self.tier == AcademicTier.FACULTY:
            return 60
        return 14

@dataclass
class LoanRecord:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    copy_id: str = ""
    member_id: str = ""
    checkout_date: date = field(default_factory=date.today)
    due_date: date = field(default_factory=date.today)
    return_date: Optional[date] = None
    renewal_count: int = 0
    is_closed: bool = False
