class AutoServiceError(Exception):
    """Base application exception."""


class ValidationError(AutoServiceError, ValueError):
    """Invalid input data."""


class OrderNotFoundError(AutoServiceError):
    """Requested order does not exist."""


class DatabaseError(AutoServiceError):
    """Database operation failed."""


class AuthenticationError(AutoServiceError):
    """Authentication or authorization failed."""