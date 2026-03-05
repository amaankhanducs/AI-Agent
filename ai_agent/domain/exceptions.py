"""Domain exception hierarchy — maps cleanly to HTTP status codes via middleware."""


class AppError(Exception):
    """Base application error.

    All domain exceptions inherit from this class. The middleware layer
    catches these and converts them to appropriate HTTP responses.

    Attributes:
        message: Human-readable error description.
        code: Machine-readable error code for programmatic handling.
    """

    def __init__(self, message: str, code: str = "INTERNAL_ERROR") -> None:
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundError(AppError):
    """Resource was not found. Maps to HTTP 404."""

    def __init__(self, message: str, code: str = "NOT_FOUND") -> None:
        super().__init__(message=message, code=code)


class ConflictError(AppError):
    """Resource already exists or state conflict. Maps to HTTP 409."""

    def __init__(self, message: str, code: str = "CONFLICT") -> None:
        super().__init__(message=message, code=code)


class ValidationError(AppError):
    """Input validation failed. Maps to HTTP 422."""

    def __init__(self, message: str, code: str = "VALIDATION_ERROR") -> None:
        super().__init__(message=message, code=code)


class AuthenticationError(AppError):
    """Authentication failed — invalid credentials or token. Maps to HTTP 401."""

    def __init__(self, message: str, code: str = "AUTHENTICATION_ERROR") -> None:
        super().__init__(message=message, code=code)


class AuthorizationError(AppError):
    """Insufficient permissions. Maps to HTTP 403."""

    def __init__(self, message: str, code: str = "AUTHORIZATION_ERROR") -> None:
        super().__init__(message=message, code=code)


class ExternalServiceError(AppError):
    """External service call failed (LLM API, S3, Milvus, etc.). Maps to HTTP 502."""

    def __init__(self, message: str, code: str = "EXTERNAL_SERVICE_ERROR") -> None:
        super().__init__(message=message, code=code)


class RateLimitError(AppError):
    """Rate limit exceeded. Maps to HTTP 429."""

    def __init__(self, message: str, code: str = "RATE_LIMIT_ERROR") -> None:
        super().__init__(message=message, code=code)
