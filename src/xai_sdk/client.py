"""xAI SDK Client Module.

This module provides the base client infrastructure for connecting to the xAI API
via gRPC. It handles authentication, connection management, retry policies, and
channel configuration.

Classes:
    BaseClient: Abstract base class defining the interface for xAI API clients.
        Subclasses implement synchronous or asynchronous communication patterns.

Functions:
    create_channel_credentials: Creates gRPC channel credentials with API key
        authentication and optional custom metadata.

Configuration:
    The module defines sensible defaults for gRPC communication:
    - Automatic retries with exponential backoff for transient failures
    - 20 MiB message size limits for large payloads
    - Keepalive settings to maintain long-lived connections
    - 27-minute default timeout for extended operations

Authentication:
    API keys can be provided directly or read from environment variables:
    - XAI_API_KEY: Primary API key for xAI services
    - XAI_MANAGEMENT_KEY: Management API key for administrative operations

    Keys can be obtained from the xAI console at https://console.x.ai

Example:
    Typical usage involves instantiating a concrete client subclass::

        from xai_sdk import Client

        # API key from environment variable XAI_API_KEY
        client = Client()

        # Or provide API key directly
        client = Client(api_key="your-api-key")

Note:
    This module provides the base infrastructure. For actual API interactions,
    use the concrete Client class from the xai_sdk package, which extends
    BaseClient with service-specific functionality.
"""

import abc
import json
import sys
from typing import Any, Optional, Sequence
from urllib.parse import urlparse

import grpc

from .__about__ import __version__

# Retries if the service returns a retryable error.
# UNAVAILABLE: Service temporarily unavailable (e.g., server restart, network issues)
# RESOURCE_EXHAUSTED: Rate limit exceeded - backing off allows quota to recover
_DEFAULT_SERVICE_CONFIG_JSON = json.dumps(
    {
        "methodConfig": [
            {
                "name": [{}],
                "retryPolicy": {
                    "maxAttempts": 5,
                    "initialBackoff": "0.1s",
                    "maxBackoff": "1s",
                    "backoffMultiplier": 2,
                    "retryableStatusCodes": ["UNAVAILABLE", "RESOURCE_EXHAUSTED"],
                },
            }
        ]
    }
)

_MIB = 1 << 20  # 1 MiB

_DEFAULT_CHANNEL_OPTIONS: Sequence[tuple[str, Any]] = [
    ("grpc.max_send_message_length", 20 * _MIB),
    ("grpc.max_receive_message_length", 20 * _MIB),
    ("grpc.enable_retries", 1),
    ("grpc.service_config", _DEFAULT_SERVICE_CONFIG_JSON),
    ("grpc.keepalive_time_ms", 30000),
    ("grpc.keepalive_timeout_ms", 10000),
    ("grpc.keepalive_permit_without_calls", 1),
    ("grpc.http2.max_pings_without_data", 0),
]

_DEFAULT_RPC_TIMEOUT_SECONDS = 27 * 60

# Localhost hostnames for local development and testing
_LOCALHOST_HOSTNAMES = frozenset({"localhost", "127.0.0.1", "::1"})


def is_localhost(host: str) -> bool:
    """Determine if a host string refers to localhost.

    Uses proper URL parsing to extract the hostname, handling various formats:
    - "localhost" or "localhost:8080"
    - "127.0.0.1" or "127.0.0.1:8080"
    - "::1" or "[::1]:8080" (IPv6 loopback)

    Args:
        host: The host string to check. May include a port number.

    Returns:
        True if the host refers to localhost, False otherwise.
    """
    # urlparse requires a scheme to properly parse host:port format
    # Adding a dummy scheme allows correct parsing of "localhost:8080"
    parsed = urlparse(f"//{host}")
    hostname = parsed.hostname or ""
    return hostname.lower() in _LOCALHOST_HOSTNAMES


class BaseClient(abc.ABC):
    """Base Client for connecting to the xAI API.

    The client uses an API key, which is either read from the environment variable `XAI_API_KEY` or
    provided by the `api_key` constructor argument. API keys can be created and managed in our API
    console, which is available under console.x.ai.

    The API is hosted on api.x.ai, and we connect via port 443.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        management_api_key: Optional[str] = None,
        *,
        api_host: str = "api.x.ai",
        management_api_host: str = "management-api.x.ai",
        metadata: Optional[tuple[tuple[str, str], ...]] = None,
        channel_options: Optional[list[tuple[str, Any]]] = None,
        timeout: Optional[float] = None,
        use_insecure_channel: bool = False,
    ) -> None:
        """Initializes a new instance of the `Client` class.

        Args:
            api_key: API key to use. If unspecified, the API key is read from the `XAI_API_KEY`
                environment variable.
            management_api_key: Management API key to use. If unspecified, the Management API key is read from the
                `XAI_MANAGEMENT_KEY` environment variable.
            api_host: Hostname of the API server.
            management_api_host: Hostname of the Management API server.
            metadata: Metadata to be sent with each gRPC request. Each tuple should contain a
                key/value pair.
            channel_options: Additional channel options to be sent with each gRPC request, the options defined here
                will override the default options if they have the same name.
            timeout: The timeout in seconds for all gRPC requests using this client. If not set, the default
                timeout of 27 minutes (1620 seconds) will be used.
            use_insecure_channel: Whether to use an insecure gRPC channel. If True, an insecure gRPC client
                is used for the underlying connection, though the API key will still be applied
                to outgoing requests via metadata through gRPC interceptors. Defaults to False.

        Raises:
            ValueError: If the `XAI_API_KEY` environment variable is not set.
            ValueError: If the API key is empty.
        """
        channel_options = channel_options or []
        user_defined_options = {option[0] for option in channel_options}
        default_options = [option for option in _DEFAULT_CHANNEL_OPTIONS if option[0] not in user_defined_options]
        timeout = timeout or _DEFAULT_RPC_TIMEOUT_SECONDS

        # Add the xAI SDK version and language to the metadata
        metadata = (metadata or ()) + (
            ("xai-sdk-version", f"python/{__version__}"),
            ("xai-sdk-language", f"python/{sys.version_info.major}.{sys.version_info.minor}"),
        )

        self._init(
            api_key,
            management_api_key,
            api_host,
            management_api_host,
            metadata,
            default_options + channel_options,
            timeout,
            use_insecure_channel,
        )

    @abc.abstractmethod
    def _init(
        self,
        api_key: Optional[str],
        management_api_key: Optional[str],
        api_host: str,
        management_api_host: str,
        metadata: Optional[tuple[tuple[str, str], ...]],
        channel_options: Sequence[tuple[str, Any]],
        timeout: float,
        use_insecure_channel: bool,  # noqa: FBT001
    ) -> None:
        """Initializes the client instance.

        Security Note:
            API keys are stored in memory as plain Python strings for the lifetime
            of the client instance. This is standard practice for SDK clients, but
            security-conscious users should be aware of the following:

            - API keys remain in process memory until the client is garbage collected
            - Memory may be swapped to disk by the operating system
            - Core dumps or memory inspection tools could expose the key
            - Python strings are immutable and cannot be securely zeroed

            For high-security environments, consider:

            - Using short-lived API keys with regular rotation
            - Running the client in isolated processes or containers
            - Disabling core dumps in production environments
            - Using environment variables rather than hardcoded keys
        """


def create_channel_credentials(
    api_key: str, api_host: str, metadata: Optional[tuple[tuple[str, str], ...]]
) -> grpc.ChannelCredentials:
    """Creates the credentials for the gRPC channel.

    Args:
        api_key: The API key to use for authentication.
        api_host: The host of the API server.
        metadata: Metadata to be sent with each gRPC request.

    Returns:
        The credentials for the gRPC channel.
    """
    if not api_key:
        raise ValueError(
            "Empty xAI API key provided. "
            "The API key cannot be an empty string or contain only whitespace. "
            "Please verify your API key is correctly configured. "
            "You can obtain a new API key from the xAI console at https://console.x.ai"
        )

    # Create a channel to connect to the API host. Use the API key for authentication.
    call_credentials = grpc.metadata_call_credentials(_APIAuthPlugin(api_key, metadata))
    if is_localhost(api_host):
        channel_credentials = grpc.local_channel_credentials()
    else:
        channel_credentials = grpc.ssl_channel_credentials()
    return grpc.composite_channel_credentials(channel_credentials, call_credentials)


class _APIAuthPlugin(grpc.AuthMetadataPlugin):
    """A specification for API-key based authentication.

    Security Note:
        The API key is stored as a plain Python string in memory for the lifetime
        of this plugin instance. Python strings are immutable and cannot be
        securely zeroed after use. For security-sensitive deployments, consider
        using short-lived API keys with regular rotation and running the client
        in isolated processes or containers.
    """

    def __init__(self, api_key: str, metadata: Optional[tuple[tuple[str, str], ...]]) -> None:
        """Initializes a new instance of the `_APIAuthPlugin` class.

        Args:
            api_key: A valid xAI API key. Stored in memory as a plain string
                for the lifetime of this plugin.
            metadata: Metadata to be sent with each gRPC request. Each tuple should contain a key/value pair.
        """
        self._api_key = api_key
        self._metadata = metadata

    def __call__(self, context: grpc.AuthMetadataContext, callback: grpc.AuthMetadataPluginCallback) -> None:
        """See `grpc.AuthMetadataPlugin.__call__`."""
        del context  # Unused.

        api_key = ("authorization", f"Bearer {self._api_key}")
        if self._metadata is not None:
            metadata = (*self._metadata, api_key)
        else:
            metadata = (api_key,)
        callback(metadata, None)
