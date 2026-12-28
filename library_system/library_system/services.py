from typing import Dict, List
from datetime import date, timedelta
from exceptions import (
    ValidationError, BookUnavailableError, BorrowingLimitExceededError,
    MaxRenewalsExceededError, OutstandingFinesError
)
from models import (
    BookTitle, BookCopy, LibraryMember, LoanRecord,
    BookCopyStatus, AcademicTier
)

class FineCalculator:
    # New daily fee policy: increased daily overdue fee
    DAILY_OVERDUE_FEE = 2.00
    FACULTY_OVERDUE_DISCOUNT = 0.50
    # Updated fine policy
    GRACE_PERIOD_DAYS = 1

    @classmethod
    def calculate_overdue_fine(cls, loan: LoanRecord, member: LibraryMember, return_date: date) -> float:
        if return_date <= loan.due_date:
            return 0.0

        overdue_days = (return_date - loan.due_date).days
        if overdue_days <= cls.GRACE_PERIOD_DAYS:
            return 0.0

        chargeable_days = overdue_days - cls.GRACE_PERIOD_DAYS
        daily_rate = cls.DAILY_OVERDUE_FEE
        if member.tier == AcademicTier.FACULTY:
            daily_rate *= cls.FACULTY_OVERDUE_DISCOUNT

        return round(chargeable_days * daily_rate, 2)


class CirculationManager:
    MAX_RENEWALS_ALLOWED = 2

    def __init__(self):
        self.catalog: Dict[str, BookTitle] = {}
        self.members: Dict[str, LibraryMember] = {}
        self.loans: List[LoanRecord] = []

    def register_book(self, book: BookTitle) -> None:
        self.catalog[book.id] = book

    def register_member(self, member: LibraryMember) -> None:
        self.members[member.id] = member

    def checkout_book(self, book_id: str, member_id: str, checkout_date: date) -> LoanRecord:
        book = self.catalog.get(book_id)
        member = self.members.get(member_id)
        if not book or not member:
            raise ValidationError("Invalid book or member reference.")

        if book.is_reference_only:
            raise ValidationError("Reference books cannot circulate outside the library.")

        if member.outstanding_fines > 10.0:
            raise OutstandingFinesError("Member has outstanding unpaid fines exceeding permissible threshold.")

        active_loans = [l for l in self.loans if l.member_id == member_id and not l.is_closed]
        if len(active_loans) >= member.max_allowed_books:
            raise BorrowingLimitExceededError("Member reached maximum concurrent borrowing quota.")

        available_copy = next((c for c in book.copies if c.status == BookCopyStatus.AVAILABLE), None)
        if not available_copy:
            raise BookUnavailableError(f"No available physical copy for '{book.title}'.")

        available_copy.status = BookCopyStatus.CHECKED_OUT
        due = checkout_date + timedelta(days=member.loan_duration_days)

        loan = LoanRecord(
            copy_id=available_copy.id,
            member_id=member.id,
            checkout_date=checkout_date,
            due_date=due,
            is_closed=False
        )
        self.loans.append(loan)
        return loan

    def renew_loan(self, loan_id: str, member: LibraryMember) -> None:
        loan = next((l for l in self.loans if l.id == loan_id and not l.is_closed), None)
        if not loan:
            raise ValidationError("Active loan not found.")

        if loan.renewal_count >= self.MAX_RENEWALS_ALLOWED:
            raise MaxRenewalsExceededError("Maximum renewal limit reached for this loan record.")

        loan.renewal_count += 1
        loan.due_date += timedelta(days=member.loan_duration_days)

    def return_book(self, loan_id: str, return_date: date) -> float:
        loan = next((l for l in self.loans if l.id == loan_id and not l.is_closed), None)
        if not loan:
            raise ValidationError("Active loan not found.")

        member = self.members[loan.member_id]
        fine = FineCalculator.calculate_overdue_fine(loan, member, return_date)
        member.outstanding_fines += fine

        # Free physical copy
        for title in self.catalog.values():
            for copy in title.copies:
                if copy.id == loan.copy_id:
                    copy.status = BookCopyStatus.AVAILABLE
                    break

        loan.return_date = return_date
        loan.is_closed = True
        return fine
