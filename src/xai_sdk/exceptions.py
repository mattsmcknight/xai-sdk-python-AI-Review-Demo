"""Custom exceptions for the xAI SDK.

This module provides a hierarchy of exceptions that allow users to
programmatically handle different error conditions without parsing
gRPC status codes directly.
"""
from typing import Optional

try:
    import grpc
except ImportError:
    grpc = None  # type: ignore


class XAIError(Exception):
    """Base exception for all xAI SDK errors.

    Attributes:
        message: Human-readable error description.
        grpc_error: The underlying gRPC error, if any.
        status_code: The gRPC status code, if available.
        details: Additional error details from the server.
    """
    def __init__(
        self,
        message: str,
        grpc_error: Optional["grpc.RpcError"] = None,
    ) -> None:
        super().__init__(message)
        self.grpc_error = grpc_error
        self.status_code = grpc_error.code() if grpc_error else None
        self.details = grpc_error.details() if grpc_error else None


class XAIAuthenticationError(XAIError):
    """API key is missing, invalid, or expired.

    Corresponds to gRPC UNAUTHENTICATED status.
    """


class XAIPermissionDeniedError(XAIError):
    """Insufficient permissions for the requested operation.

    Corresponds to gRPC PERMISSION_DENIED status.
    """


class XAIRateLimitError(XAIError):
    """Rate limit exceeded. Retry after backoff.

    Corresponds to gRPC RESOURCE_EXHAUSTED status.
    """


class XAIValidationError(XAIError):
    """Invalid request parameters.

    Corresponds to gRPC INVALID_ARGUMENT status.
    """


class XAITimeoutError(XAIError):
    """Request or polling operation timed out.

    Corresponds to gRPC DEADLINE_EXCEEDED status.
    """


class XAINotFoundError(XAIError):
    """Requested resource was not found.

    Corresponds to gRPC NOT_FOUND status.
    """


class XAIServiceError(XAIError):
    """Server-side error occurred.

    Corresponds to gRPC INTERNAL or UNAVAILABLE status.
    """


# gRPC status code to exception mapping
_STATUS_CODE_MAP: dict["grpc.StatusCode", type[XAIError]] = {}


def _init_status_map() -> None:
    """Initialize the status code map after grpc is imported."""
    global _STATUS_CODE_MAP
    if grpc is None:
        return
    _STATUS_CODE_MAP = {
        grpc.StatusCode.UNAUTHENTICATED: XAIAuthenticationError,
        grpc.StatusCode.PERMISSION_DENIED: XAIPermissionDeniedError,
        grpc.StatusCode.RESOURCE_EXHAUSTED: XAIRateLimitError,
        grpc.StatusCode.INVALID_ARGUMENT: XAIValidationError,
        grpc.StatusCode.DEADLINE_EXCEEDED: XAITimeoutError,
        grpc.StatusCode.NOT_FOUND: XAINotFoundError,
        grpc.StatusCode.UNAVAILABLE: XAIServiceError,
        grpc.StatusCode.INTERNAL: XAIServiceError,
    }


def translate_grpc_error(error: "grpc.RpcError") -> XAIError:
    """Translate a gRPC error to an SDK-specific exception.

    Args:
        error: The gRPC RpcError to translate.

    Returns:
        An appropriate XAIError subclass instance.
    """
    if not _STATUS_CODE_MAP:
        _init_status_map()
    exc_class = _STATUS_CODE_MAP.get(error.code(), XAIError)
    return exc_class(error.details() or str(error), grpc_error=error)