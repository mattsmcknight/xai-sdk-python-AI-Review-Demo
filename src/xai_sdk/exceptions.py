"""Custom exceptions for the xAI SDK.

This module provides a hierarchy of exceptions that allow users to catch and handle
specific error conditions without needing to understand gRPC status codes directly.

Example usage:
    from xai_sdk import Client
    from xai_sdk.exceptions import XAIRateLimitError, XAIAuthenticationError

    client = Client()
    try:
        response = client.chat.create(model="grok-3").sample()
    except XAIRateLimitError as e:
        # Handle rate limiting - maybe wait and retry
        # Access metadata if available: e.request_id, e.grpc_metadata
        pass
    except XAIAuthenticationError:
        # Handle auth error - check API key
        pass
"""

from typing import Any

import grpc


class XAIError(Exception):
    """Base exception for all xAI SDK errors.

    All SDK-specific exceptions inherit from this class, allowing users
    to catch all xAI-related errors with a single except clause.

    Attributes:
        message: The error message.
        grpc_code: The gRPC status code (if originating from gRPC).
        grpc_metadata: Trailing metadata from the gRPC response (request IDs, etc.).
        request_id: The request ID from server metadata (if available).
    """

    def __init__(
        self,
        message: str,
        *,
        grpc_code: "grpc.StatusCode | None" = None,
        grpc_metadata: "dict[str, Any] | None" = None,
    ) -> None:
        """Initialize the exception with message and optional gRPC metadata.

        Args:
            message: The error message.
            grpc_code: The gRPC status code (optional).
            grpc_metadata: Trailing metadata from the gRPC response (optional).
        """
        super().__init__(message)
        self.message = message
        self.grpc_code = grpc_code
        self.grpc_metadata = grpc_metadata or {}
        # Extract common metadata fields for convenience
        self.request_id = self.grpc_metadata.get("x-request-id")


class XAIAuthenticationError(XAIError):
    """API key missing, invalid, or expired.

    This exception corresponds to gRPC status code UNAUTHENTICATED.
    Check that your API key is valid and not expired.
    """


class XAIPermissionDeniedError(XAIError):
    """Insufficient permissions for the requested operation.

    This exception corresponds to gRPC status code PERMISSION_DENIED.
    The authenticated user does not have permission to perform this action.
    """


class XAIRateLimitError(XAIError):
    """Rate limit exceeded.

    This exception corresponds to gRPC status code RESOURCE_EXHAUSTED.
    Consider implementing exponential backoff and retry logic.
    """


class XAIValidationError(XAIError):
    """Invalid request parameters.

    This exception corresponds to gRPC status code INVALID_ARGUMENT.
    Check the request parameters for correctness.
    """


class XAINotFoundError(XAIError):
    """Resource not found.

    This exception corresponds to gRPC status code NOT_FOUND.
    The requested resource (e.g., file, collection) does not exist.
    """


class XAITimeoutError(XAIError):
    """Request or polling timeout.

    This exception corresponds to gRPC status code DEADLINE_EXCEEDED.
    The request took too long to complete. Consider increasing the timeout
    or breaking the request into smaller operations.
    """


class XAIServiceError(XAIError):
    """Server-side error.

    This exception corresponds to gRPC status codes INTERNAL or UNAVAILABLE.
    This typically indicates a problem on the server side. Retrying the
    request may help.
    """


class XAIRequestExpiredError(XAIError):
    """Deferred request has expired (exceeded timeout).

    The deferred request exceeded the server-side timeout and is no longer
    available. Consider using a longer timeout or retry the request with
    fresh parameters.
    """


class XAIPollingTimeoutError(XAITimeoutError):
    """Polling operation timed out.

    The client-side polling operation exceeded its configured timeout.
    The server may still be processing the request. Consider increasing
    the timeout or polling interval.
    """


def translate_grpc_error(grpc_error: grpc.RpcError) -> XAIError:
    """Translate gRPC errors to SDK-specific exceptions.

    This utility function converts gRPC errors into the appropriate
    XAIError subclass based on the gRPC status code. It also extracts
    and preserves trailing metadata (request IDs, rate limit info, etc.)
    for debugging and monitoring purposes.

    Args:
        grpc_error: The gRPC error to translate.

    Returns:
        An appropriate XAIError subclass instance with preserved metadata.

    Example:
        try:
            response = stub.SomeMethod(request)
        except grpc.RpcError as e:
            raise translate_grpc_error(e) from e
    """
    code = grpc_error.code()
    details = grpc_error.details()

    # Extract trailing metadata if available
    metadata: dict[str, Any] = {}
    if hasattr(grpc_error, "trailing_metadata") and callable(grpc_error.trailing_metadata):
        try:
            trailing_metadata = grpc_error.trailing_metadata()
            if trailing_metadata:
                metadata = {key: value for key, value in trailing_metadata}
        except Exception:
            # Metadata extraction is best-effort; don't fail if unavailable
            pass

    mapping = {
        grpc.StatusCode.UNAUTHENTICATED: XAIAuthenticationError,
        grpc.StatusCode.PERMISSION_DENIED: XAIPermissionDeniedError,
        grpc.StatusCode.RESOURCE_EXHAUSTED: XAIRateLimitError,
        grpc.StatusCode.INVALID_ARGUMENT: XAIValidationError,
        grpc.StatusCode.NOT_FOUND: XAINotFoundError,
        grpc.StatusCode.DEADLINE_EXCEEDED: XAITimeoutError,
        grpc.StatusCode.INTERNAL: XAIServiceError,
        grpc.StatusCode.UNAVAILABLE: XAIServiceError,
    }

    exception_class = mapping.get(code, XAIServiceError)
    return exception_class(
        details or str(grpc_error),
        grpc_code=code,
        grpc_metadata=metadata,
    )
