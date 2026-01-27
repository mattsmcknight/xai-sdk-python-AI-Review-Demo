"""Custom exceptions for the xAI SDK.

This module provides a hierarchy of exceptions that allow users to catch and handle
specific error conditions without needing to understand gRPC status codes directly.

Example usage:
    from xai_sdk import Client
    from xai_sdk.exceptions import XAIRateLimitError, XAIAuthenticationError

    client = Client()
    try:
        response = client.chat.create(model="grok-3").sample()
    except XAIRateLimitError:
        # Handle rate limiting - maybe wait and retry
        pass
    except XAIAuthenticationError:
        # Handle auth error - check API key
        pass
"""

import grpc


class XAIError(Exception):
    """Base exception for all xAI SDK errors.

    All SDK-specific exceptions inherit from this class, allowing users
    to catch all xAI-related errors with a single except clause.
    """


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


def translate_grpc_error(grpc_error: grpc.RpcError) -> XAIError:
    """Translate gRPC errors to SDK-specific exceptions.

    This utility function converts gRPC errors into the appropriate
    XAIError subclass based on the gRPC status code.

    Args:
        grpc_error: The gRPC error to translate.

    Returns:
        An appropriate XAIError subclass instance.

    Example:
        try:
            response = stub.SomeMethod(request)
        except grpc.RpcError as e:
            raise translate_grpc_error(e) from e
    """
    code = grpc_error.code()
    details = grpc_error.details()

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
    return exception_class(details or str(grpc_error))
