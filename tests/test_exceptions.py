"""Tests for the xAI SDK exception hierarchy and utilities."""

from unittest import mock

import grpc
import pytest

import xai_sdk
from xai_sdk.exceptions import (
    XAIAuthenticationError,
    XAIError,
    XAINotFoundError,
    XAIPermissionDeniedError,
    XAIPollingTimeoutError,
    XAIRateLimitError,
    XAIRequestExpiredError,
    XAIServiceError,
    XAITimeoutError,
    XAIValidationError,
    translate_grpc_error,
)


class TestExceptionHierarchy:
    """Tests for the exception class hierarchy."""

    def test_xai_error_inherits_from_exception(self):
        """XAIError should inherit from Exception."""
        assert issubclass(XAIError, Exception)

    def test_all_exceptions_exist(self):
        """All expected exception classes should exist."""
        assert XAIError is not None
        assert XAIAuthenticationError is not None
        assert XAIPermissionDeniedError is not None
        assert XAIRateLimitError is not None
        assert XAIValidationError is not None
        assert XAINotFoundError is not None
        assert XAITimeoutError is not None
        assert XAIServiceError is not None
        assert XAIRequestExpiredError is not None
        assert XAIPollingTimeoutError is not None

    def test_all_exceptions_inherit_from_xai_error(self):
        """All SDK exceptions should inherit from XAIError."""
        exceptions = [
            XAIAuthenticationError,
            XAIPermissionDeniedError,
            XAIRateLimitError,
            XAIValidationError,
            XAINotFoundError,
            XAITimeoutError,
            XAIServiceError,
            XAIRequestExpiredError,
            XAIPollingTimeoutError,
        ]
        for exc_class in exceptions:
            assert issubclass(exc_class, XAIError), f"{exc_class.__name__} should inherit from XAIError"

    def test_polling_timeout_inherits_from_timeout_error(self):
        """XAIPollingTimeoutError should also inherit from XAITimeoutError."""
        assert issubclass(XAIPollingTimeoutError, XAITimeoutError)

    def test_exceptions_can_be_raised_with_message(self):
        """All exceptions should be raisable with a message."""
        exceptions = [
            XAIError,
            XAIAuthenticationError,
            XAIPermissionDeniedError,
            XAIRateLimitError,
            XAIValidationError,
            XAINotFoundError,
            XAITimeoutError,
            XAIServiceError,
            XAIRequestExpiredError,
            XAIPollingTimeoutError,
        ]
        for exc_class in exceptions:
            with pytest.raises(exc_class) as exc_info:
                raise exc_class("test message")
            assert str(exc_info.value) == "test message"

    def test_exceptions_can_be_caught_as_xai_error(self):
        """All SDK exceptions should be catchable as XAIError."""
        exceptions = [
            XAIAuthenticationError,
            XAIPermissionDeniedError,
            XAIRateLimitError,
            XAIValidationError,
            XAINotFoundError,
            XAITimeoutError,
            XAIServiceError,
            XAIRequestExpiredError,
            XAIPollingTimeoutError,
        ]
        for exc_class in exceptions:
            try:
                raise exc_class("test")
            except XAIError:
                pass  # Expected - should be caught
            else:
                pytest.fail(f"{exc_class.__name__} was not caught as XAIError")


class TestTranslateGrpcError:
    """Tests for the translate_grpc_error utility function."""

    def _make_mock_rpc_error(self, code: grpc.StatusCode, details: str) -> mock.MagicMock:
        """Create a mock gRPC RpcError with the given code and details."""
        # Don't use spec= since RpcError doesn't expose code() and details() directly
        # Those come from subclasses like _InactiveRpcError
        error = mock.MagicMock()
        error.code.return_value = code
        error.details.return_value = details
        return error

    def test_unauthenticated_translates_to_authentication_error(self):
        """UNAUTHENTICATED should translate to XAIAuthenticationError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.UNAUTHENTICATED, "Invalid API key")
        result = translate_grpc_error(error)
        assert isinstance(result, XAIAuthenticationError)
        assert str(result) == "Invalid API key"

    def test_permission_denied_translates_to_permission_denied_error(self):
        """PERMISSION_DENIED should translate to XAIPermissionDeniedError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.PERMISSION_DENIED, "Access denied")
        result = translate_grpc_error(error)
        assert isinstance(result, XAIPermissionDeniedError)
        assert str(result) == "Access denied"

    def test_resource_exhausted_translates_to_rate_limit_error(self):
        """RESOURCE_EXHAUSTED should translate to XAIRateLimitError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.RESOURCE_EXHAUSTED, "Rate limit exceeded")
        result = translate_grpc_error(error)
        assert isinstance(result, XAIRateLimitError)
        assert str(result) == "Rate limit exceeded"

    def test_invalid_argument_translates_to_validation_error(self):
        """INVALID_ARGUMENT should translate to XAIValidationError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.INVALID_ARGUMENT, "Invalid parameter")
        result = translate_grpc_error(error)
        assert isinstance(result, XAIValidationError)
        assert str(result) == "Invalid parameter"

    def test_not_found_translates_to_not_found_error(self):
        """NOT_FOUND should translate to XAINotFoundError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.NOT_FOUND, "Resource not found")
        result = translate_grpc_error(error)
        assert isinstance(result, XAINotFoundError)
        assert str(result) == "Resource not found"

    def test_deadline_exceeded_translates_to_timeout_error(self):
        """DEADLINE_EXCEEDED should translate to XAITimeoutError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.DEADLINE_EXCEEDED, "Request timed out")
        result = translate_grpc_error(error)
        assert isinstance(result, XAITimeoutError)
        assert str(result) == "Request timed out"

    def test_internal_translates_to_service_error(self):
        """INTERNAL should translate to XAIServiceError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.INTERNAL, "Internal server error")
        result = translate_grpc_error(error)
        assert isinstance(result, XAIServiceError)
        assert str(result) == "Internal server error"

    def test_unavailable_translates_to_service_error(self):
        """UNAVAILABLE should translate to XAIServiceError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.UNAVAILABLE, "Service unavailable")
        result = translate_grpc_error(error)
        assert isinstance(result, XAIServiceError)
        assert str(result) == "Service unavailable"

    def test_unknown_status_defaults_to_service_error(self):
        """Unknown status codes should default to XAIServiceError."""
        error = self._make_mock_rpc_error(grpc.StatusCode.ABORTED, "Operation aborted")
        result = translate_grpc_error(error)
        assert isinstance(result, XAIServiceError)
        assert str(result) == "Operation aborted"

    def test_empty_details_uses_string_representation(self):
        """When details is empty, the string representation of the error should be used."""
        error = self._make_mock_rpc_error(grpc.StatusCode.UNAUTHENTICATED, "")
        error.__str__ = mock.MagicMock(return_value="<RpcError: UNAUTHENTICATED>")
        result = translate_grpc_error(error)
        assert isinstance(result, XAIAuthenticationError)
        assert str(result) == "<RpcError: UNAUTHENTICATED>"

    def test_none_details_uses_string_representation(self):
        """When details is None, the string representation of the error should be used."""
        error = self._make_mock_rpc_error(grpc.StatusCode.NOT_FOUND, None)
        error.__str__ = mock.MagicMock(return_value="<RpcError: NOT_FOUND>")
        result = translate_grpc_error(error)
        assert isinstance(result, XAINotFoundError)
        # None is falsy, so it should use str(error)
        assert str(result) == "<RpcError: NOT_FOUND>"

    def test_metadata_preserved_from_grpc_error(self):
        """Trailing metadata from gRPC error should be preserved in exception."""
        error = self._make_mock_rpc_error(grpc.StatusCode.RESOURCE_EXHAUSTED, "Rate limited")
        # Add trailing metadata
        error.trailing_metadata.return_value = [
            ("x-request-id", "req-123"),
            ("x-rate-limit-remaining", "0"),
        ]
        result = translate_grpc_error(error)
        assert result.grpc_code == grpc.StatusCode.RESOURCE_EXHAUSTED
        assert result.grpc_metadata == {
            "x-request-id": "req-123",
            "x-rate-limit-remaining": "0",
        }
        assert result.request_id == "req-123"

    def test_exception_metadata_attributes(self):
        """XAIError should have metadata attributes available."""
        exc = XAIError(
            "test message",
            grpc_code=grpc.StatusCode.INTERNAL,
            grpc_metadata={"x-request-id": "req-456", "custom-header": "value"},
        )
        assert exc.message == "test message"
        assert exc.grpc_code == grpc.StatusCode.INTERNAL
        assert exc.grpc_metadata == {"x-request-id": "req-456", "custom-header": "value"}
        assert exc.request_id == "req-456"


class TestExceptionExports:
    """Tests for exception exports from the package."""

    def test_exceptions_exported_from_main_package(self):
        """All exceptions should be importable from xai_sdk."""
        assert hasattr(xai_sdk, "XAIError")
        assert hasattr(xai_sdk, "XAIAuthenticationError")
        assert hasattr(xai_sdk, "XAIPermissionDeniedError")
        assert hasattr(xai_sdk, "XAIRateLimitError")
        assert hasattr(xai_sdk, "XAIValidationError")
        assert hasattr(xai_sdk, "XAINotFoundError")
        assert hasattr(xai_sdk, "XAITimeoutError")
        assert hasattr(xai_sdk, "XAIServiceError")
        assert hasattr(xai_sdk, "XAIRequestExpiredError")
        assert hasattr(xai_sdk, "XAIPollingTimeoutError")
        assert hasattr(xai_sdk, "translate_grpc_error")

    def test_exceptions_in_package_all(self):
        """All exceptions should be listed in __all__."""
        assert "XAIError" in xai_sdk.__all__
        assert "XAIAuthenticationError" in xai_sdk.__all__
        assert "XAIPermissionDeniedError" in xai_sdk.__all__
        assert "XAIRateLimitError" in xai_sdk.__all__
        assert "XAIValidationError" in xai_sdk.__all__
        assert "XAINotFoundError" in xai_sdk.__all__
        assert "XAITimeoutError" in xai_sdk.__all__
        assert "XAIServiceError" in xai_sdk.__all__
        assert "XAIRequestExpiredError" in xai_sdk.__all__
        assert "XAIPollingTimeoutError" in xai_sdk.__all__
        assert "translate_grpc_error" in xai_sdk.__all__
