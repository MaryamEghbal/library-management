class LibraryException(Exception):
    """Base domain exception for library operations."""
    pass

class ValidationError(LibraryException):
    pass

class BookUnavailableError(LibraryException):
    pass

class BorrowingLimitExceededError(LibraryException):
    pass

class MaxRenewalsExceededError(LibraryException):
    pass

class OutstandingFinesError(LibraryException):
    pass
