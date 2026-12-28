import pytest
from models import BookTitle, BookCopy, BookCopyStatus, LibraryMember, AcademicTier

@pytest.fixture
def clean_code_book():
    book = BookTitle(isbn="978-0132350884", title="Clean Code", author="Robert C. Martin", is_reference_only=False)
    book.copies = [
        BookCopy(barcode="BC-001", status=BookCopyStatus.AVAILABLE),
        BookCopy(barcode="BC-002", status=BookCopyStatus.AVAILABLE)
    ]
    return book

@pytest.fixture
def undergrad_member():
    return LibraryMember(full_name="Sam Fisher", email="sam@univ.edu", tier=AcademicTier.UNDERGRADUATE)

@pytest.fixture
def faculty_member():
    return LibraryMember(full_name="Dr. Alan Turing", email="turing@univ.edu", tier=AcademicTier.FACULTY)
