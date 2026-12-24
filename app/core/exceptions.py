class SDMSException(Exception):
    """Base class of every business error in the project."""

    status_code: int = 400
    error_code: str = "SDMS_ERROR"

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundException(SDMSException):
    status_code = 404
    error_code = "NOT_FOUND"


class ConflictException(SDMSException):
    status_code = 409
    error_code = "CONFLICT"


class ForbiddenException(SDMSException):
    status_code = 403
    error_code = "FORBIDDEN"


class BusinessValidationException(SDMSException):
    status_code = 422
    error_code = "BUSINESS_VALIDATION"

class AuthenticationException(SDMSException):
    """401 : on ne sait pas qui vous êtes."""
    status_code = 401
    error_code = "UNAUTHORIZED"


class ServiceUnavailableException(SDMSException):
    """503 : un service extérieur (Groq) est indisponible."""
    status_code = 503
    error_code = "SERVICE_UNAVAILABLE"