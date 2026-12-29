import pytest
from datetime import date, timedelta
from exceptions import BorrowingLimitExceededError, BookUnavailableError, MaxRenewalsExceededError, ValidationError
from models import BookCopyStatus, AcademicTier, BookTitle, BookCopy
from services import FineCalculator, CirculationManager

@pytest.mark.parametrize("overdue_days,is_faculty,expected_fine", [
    (0, False, 0.0),
    (0, True, 0.0),
    (1, False, 0.0),
    (1, True, 0.0),
    (5, False, 8.00),
    (5, True, 4.00),
    (11, False, 20.00),
    (11, True, 10.00),
])
def test_fine_calculation_rules(overdue_days, is_faculty, expected_fine, undergrad_member, faculty_member):
    member = faculty_member if is_faculty else undergrad_member
    start = date(2025, 3, 1)
    due = start + timedelta(days=14)
    returned = due + timedelta(days=overdue_days)

    from models import LoanRecord
    loan = LoanRecord(due_date=due)
    fine = FineCalculator.calculate_overdue_fine(loan, member, returned)
    assert fine == expected_fine

def test_borrow_limit_exceeded_for_undergrad(undergrad_member):
    from models import BookTitle, BookCopy
    book = BookTitle(isbn="978-0132350884", title="Clean Code", author="Robert C. Martin")
    book.copies = [BookCopy(barcode=f"BC-00{i}", status=BookCopyStatus.AVAILABLE) for i in range(1, 5)]

    manager = CirculationManager()
    manager.register_book(book)
    manager.register_member(undergrad_member)

    today = date(2025, 1, 1)
    manager.checkout_book(book.id, undergrad_member.id, today)
    manager.checkout_book(book.id, undergrad_member.id, today)
    manager.checkout_book(book.id, undergrad_member.id, today)

    with pytest.raises(BorrowingLimitExceededError):
        manager.checkout_book(book.id, undergrad_member.id, today)

def test_borrow_limit_enforcement(clean_code_book, undergrad_member):
    manager = CirculationManager()
    manager.register_book(clean_code_book)
    manager.register_member(undergrad_member)

    # Undergrad max allowed is 3
    today = date(2025, 1, 1)
    manager.checkout_book(clean_code_book.id, undergrad_member.id, today) # 1
    manager.checkout_book(clean_code_book.id, undergrad_member.id, today) # 2

    # All copies exhausted
    with pytest.raises(BookUnavailableError):
        manager.checkout_book(clean_code_book.id, undergrad_member.id, today)

def test_reference_only_books_cannot_checkout(clean_code_book, undergrad_member):
    clean_code_book.is_reference_only = True
    manager = CirculationManager()
    manager.register_book(clean_code_book)
    manager.register_member(undergrad_member)

    with pytest.raises(ValidationError) as exc:
        manager.checkout_book(clean_code_book.id, undergrad_member.id, date.today())
    assert "Reference books cannot circulate" in str(exc.value)

def test_renewal_exhaustion(clean_code_book, undergrad_member):
    manager = CirculationManager()
    manager.register_book(clean_code_book)
    manager.register_member(undergrad_member)

    loan = manager.checkout_book(clean_code_book.id, undergrad_member.id, date(2025, 2, 1))
    manager.renew_loan(loan.id, undergrad_member) # 1
    manager.renew_loan(loan.id, undergrad_member) # 2

    with pytest.raises(MaxRenewalsExceededError):
        manager.renew_loan(loan.id, undergrad_member)
