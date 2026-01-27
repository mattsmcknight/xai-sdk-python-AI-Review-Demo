from . import aio, sync
from .__about__ import __version__
from .aio.client import Client as AsyncClient
from .exceptions import (
    XAIAuthenticationError,
    XAIError,
    XAINotFoundError,
    XAIPermissionDeniedError,
    XAIRateLimitError,
    XAIServiceError,
    XAITimeoutError,
    XAIValidationError,
    translate_grpc_error,
)
from .sync.client import Client

__all__ = [
    "AsyncClient",
    "Client",
    "__version__",
    "aio",
    "sync",
    "XAIError",
    "XAIAuthenticationError",
    "XAIPermissionDeniedError",
    "XAIRateLimitError",
    "XAIValidationError",
    "XAINotFoundError",
    "XAITimeoutError",
    "XAIServiceError",
    "translate_grpc_error",
]
