"""Custom exception classes for CertEye."""


class ValidationError(Exception):
    """Raised when input validation fails."""


class NotFoundError(Exception):
    """Raised when a requested resource cannot be found."""


class ConflictError(Exception):
    """Raised when a unique constraint conflict occurs."""


class ServiceError(Exception):
    """Raised when a service operation fails unexpectedly."""
