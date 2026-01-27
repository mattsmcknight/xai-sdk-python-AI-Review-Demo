from typing import Optional

import grpc


# Sync interceptors
class AuthInterceptor(grpc.UnaryUnaryClientInterceptor, grpc.UnaryStreamClientInterceptor):
    """A gRPC interceptor that adds authentication headers for insecure channels.

    Security Note:
        The API key is stored as a plain Python string in memory for the lifetime
        of this interceptor instance. Python strings are immutable and cannot be
        securely zeroed after use. For security-sensitive deployments, consider
        using short-lived API keys with regular rotation and running the client
        in isolated processes or containers.
    """

    def __init__(self, api_key: str, metadata: Optional[tuple[tuple[str, str], ...]] = None) -> None:
        """Initialize the AuthInterceptor with API key and optional metadata.

        Args:
            api_key: The API key for authentication. Stored in memory as a plain
                string for the lifetime of this interceptor.
            metadata: Optional additional metadata to include with each request.
        """
        self._api_key = api_key
        self._metadata = metadata

    def _add_auth_metadata(self, client_call_details):
        """Adds authentication metadata to the call details."""
        existing_metadata = list(client_call_details.metadata or [])

        auth_header = ("authorization", f"Bearer {self._api_key}")
        existing_metadata.append(auth_header)

        if self._metadata:
            existing_metadata.extend(self._metadata)

        return client_call_details._replace(metadata=existing_metadata)

    def intercept_unary_unary(self, continuation, client_call_details, request) -> grpc.Call:
        """Intercept unary-unary calls to add authentication metadata."""
        new_details = self._add_auth_metadata(client_call_details)
        return continuation(new_details, request)

    def intercept_unary_stream(self, continuation, client_call_details, request) -> grpc.Call:
        """Intercept unary-stream calls to add authentication metadata."""
        new_details = self._add_auth_metadata(client_call_details)
        return continuation(new_details, request)


class TimeoutInterceptor(grpc.UnaryUnaryClientInterceptor, grpc.UnaryStreamClientInterceptor):
    """A gRPC interceptor that sets a default timeout for all requests.

    This interceptor only applies the default timeout if the caller has not
    already specified a timeout. User-specified timeouts take precedence.
    """

    def __init__(self, timeout: float) -> None:
        """Initializes a new instance of the `TimeoutInterceptor` class.

        Args:
            timeout: The default timeout in seconds applied to requests when no
                user-specified timeout is provided.
        """
        self.timeout = timeout

    def _intercept_call(self, continuation, client_call_details, request) -> grpc.Call:
        # Only set timeout if not already specified by the caller
        if client_call_details.timeout is None:
            client_call_details = client_call_details._replace(timeout=self.timeout)
        return continuation(client_call_details, request)

    def intercept_unary_unary(self, continuation, client_call_details, request) -> grpc.Call:
        """Intercepts a unary-unary RPC call."""
        return self._intercept_call(continuation, client_call_details, request)

    def intercept_unary_stream(self, continuation, client_call_details, request) -> grpc.Call:
        """Intercepts a unary-stream RPC call."""
        return self._intercept_call(continuation, client_call_details, request)


# Async interceptors

# It's not possible to create a single AsyncInterceptor that can inherit from all the different rpc variants.
# see: https://github.com/grpc/grpc/issues/31442


class UnaryUnaryAuthAioInterceptor(grpc.aio.UnaryUnaryClientInterceptor):
    """Async interceptor for unary-unary calls that adds the api key to the rpc metadata.

    Security Note:
        The API key is stored as a plain Python string in memory for the lifetime
        of this interceptor instance. Python strings are immutable and cannot be
        securely zeroed after use. For security-sensitive deployments, consider
        using short-lived API keys with regular rotation and running the client
        in isolated processes or containers.
    """

    def __init__(self, api_key: str, metadata: Optional[tuple[tuple[str, str], ...]] = None) -> None:
        """Initialize the UnaryUnaryAuthAioInterceptor with API key and optional metadata.

        Args:
            api_key: The API key for authentication. Stored in memory as a plain
                string for the lifetime of this interceptor.
            metadata: Optional additional metadata to include with each request.
        """
        self._api_key = api_key
        self._metadata = metadata

    def _add_auth_metadata(self, client_call_details):
        """Adds authentication metadata to the call details."""
        existing_metadata = list(client_call_details.metadata or [])

        auth_header = ("authorization", f"Bearer {self._api_key}")
        existing_metadata.append(auth_header)

        if self._metadata:
            existing_metadata.extend(self._metadata)

        return client_call_details._replace(metadata=existing_metadata)

    async def intercept_unary_unary(self, continuation, client_call_details, request):
        """Intercept async unary-unary calls to add authentication metadata."""
        new_details = self._add_auth_metadata(client_call_details)
        return await continuation(new_details, request)  # type: ignore


class UnaryStreamAuthAioInterceptor(grpc.aio.UnaryStreamClientInterceptor):
    """Async interceptor for unary-stream calls that adds the api key to the rpc metadata.

    Security Note:
        The API key is stored as a plain Python string in memory for the lifetime
        of this interceptor instance. Python strings are immutable and cannot be
        securely zeroed after use. For security-sensitive deployments, consider
        using short-lived API keys with regular rotation and running the client
        in isolated processes or containers.
    """

    def __init__(self, api_key: str, metadata: Optional[tuple[tuple[str, str], ...]] = None) -> None:
        """Initialize the UnaryStreamAuthAioInterceptor with API key and optional metadata.

        Args:
            api_key: The API key for authentication. Stored in memory as a plain
                string for the lifetime of this interceptor.
            metadata: Optional additional metadata to include with each request.
        """
        self._api_key = api_key
        self._metadata = metadata

    def _add_auth_metadata(self, client_call_details):
        """Adds authentication metadata to the call details."""
        existing_metadata = list(client_call_details.metadata or [])

        auth_header = ("authorization", f"Bearer {self._api_key}")
        existing_metadata.append(auth_header)

        if self._metadata:
            existing_metadata.extend(self._metadata)

        return client_call_details._replace(metadata=existing_metadata)

    async def intercept_unary_stream(self, continuation, client_call_details, request):
        """Intercept async unary-stream calls to add authentication metadata."""
        new_details = self._add_auth_metadata(client_call_details)
        return await continuation(new_details, request)  # type: ignore[reportAwaitable]


class UnaryUnaryTimeoutAioInterceptor(grpc.aio.UnaryUnaryClientInterceptor):
    """Async interceptor for unary-unary calls that sets a default timeout.

    This interceptor only applies the default timeout if the caller has not
    already specified a timeout. User-specified timeouts take precedence.
    """

    def __init__(self, timeout: float) -> None:
        """Initialize the UnaryUnaryTimeoutAioInterceptor with timeout value."""
        self.timeout = timeout

    async def intercept_unary_unary(self, continuation, client_call_details, request):
        """Intercept async unary-unary calls to set timeout."""
        # Only set timeout if not already specified by the caller
        if client_call_details.timeout is None:
            client_call_details = client_call_details._replace(timeout=self.timeout)  # type: ignore
        return await continuation(client_call_details, request)


class UnaryStreamTimeoutAioInterceptor(grpc.aio.UnaryStreamClientInterceptor):
    """Async interceptor for unary-stream calls that sets a default timeout.

    This interceptor only applies the default timeout if the caller has not
    already specified a timeout. User-specified timeouts take precedence.
    """

    def __init__(self, timeout: float) -> None:
        """Initialize the UnaryStreamTimeoutAioInterceptor with timeout value."""
        self.timeout = timeout

    async def intercept_unary_stream(self, continuation, client_call_details, request):
        """Intercept async unary-stream calls to set timeout."""
        # Only set timeout if not already specified by the caller
        if client_call_details.timeout is None:
            client_call_details = client_call_details._replace(timeout=self.timeout)  # type: ignore
        return await continuation(client_call_details, request)  # type: ignore[reportAwaitable]
