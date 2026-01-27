"""Telemetry configuration and tracing setup for the xAI SDK.

This module provides OpenTelemetry-based distributed tracing capabilities. When OpenTelemetry
is not installed, all tracing operations gracefully degrade to no-ops.
"""

import os
from contextlib import contextmanager
from typing import Any, Iterator, Mapping, Optional

from xai_sdk.__about__ import __version__ as xai_sdk_version

# Try to import OpenTelemetry, provide no-op fallbacks if not available
try:
    from opentelemetry import trace as otel_trace
    from opentelemetry.sdk.resources import SERVICE_NAME, SERVICE_VERSION, Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor
    from opentelemetry.trace import SpanKind

    OPENTELEMETRY_AVAILABLE = True
except ImportError:
    OPENTELEMETRY_AVAILABLE = False
    otel_trace = None  # type: ignore[assignment]
    TracerProvider = None  # type: ignore[assignment, misc]
    SpanKind = None  # type: ignore[assignment, misc]


class _NoOpSpan:
    """A no-op span that does nothing but supports the context manager protocol."""

    def set_attribute(self, key: str, value: Any) -> None:
        """No-op set_attribute."""
        pass

    def set_attributes(self, attributes: Mapping[str, Any]) -> None:
        """No-op set_attributes."""
        pass

    def add_event(self, name: str, attributes: Optional[Mapping[str, Any]] = None) -> None:
        """No-op add_event."""
        pass

    def record_exception(self, exception: BaseException) -> None:
        """No-op record_exception."""
        pass

    def set_status(self, status: Any) -> None:
        """No-op set_status."""
        pass

    def end(self) -> None:
        """No-op end."""
        pass

    def __enter__(self) -> "_NoOpSpan":
        """Enter context manager."""
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit context manager."""
        pass


class _NoOpTracer:
    """A no-op tracer that creates no-op spans."""

    @contextmanager
    def start_as_current_span(
        self,
        name: str,
        kind: Any = None,
        attributes: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> Iterator[_NoOpSpan]:
        """Create a no-op span context manager."""
        yield _NoOpSpan()

    def start_span(
        self,
        name: str,
        kind: Any = None,
        attributes: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> _NoOpSpan:
        """Create a no-op span."""
        return _NoOpSpan()


# SpanKind constants for compatibility when OpenTelemetry is not installed
class _NoOpSpanKind:
    """No-op SpanKind constants."""

    INTERNAL = 0
    SERVER = 1
    CLIENT = 2
    PRODUCER = 3
    CONSUMER = 4


# Export SpanKind for use by other modules
if OPENTELEMETRY_AVAILABLE:
    from opentelemetry.trace import SpanKind as _SpanKind

    SpanKind = _SpanKind
else:
    SpanKind = _NoOpSpanKind  # type: ignore[assignment, misc]


class Telemetry:
    """Telemetry configuration and tracing setup for the xAI SDK.

    This class provides OpenTelemetry-based distributed tracing capabilities for monitoring
    and debugging xAI SDK operations. It allows you to configure span processors to export
    telemetry data to observability platforms.

    Note:
        OpenTelemetry is an optional dependency. To use telemetry features, install with:
            pip install xai-sdk[telemetry] or uv add xai-sdk[telemetry]

    The Telemetry class handles TracerProvider setup and configuration. You can either provide
    your own TracerProvider instance for custom configuration, or let the class create one
    automatically with sensible defaults. When a TracerProvider is auto-created, it becomes
    the global OpenTelemetry tracer provider for the entire process. The class then handles
    the configuration of different span processors (OTLP, Console) to send telemetry data
    to your preferred destinations.

    All standard OpenTelemetry environment variables are respected, including:
    - OTEL_EXPORTER_OTLP_PROTOCOL: Export protocol ("grpc" or "http/protobuf")
    - OTEL_EXPORTER_OTLP_ENDPOINT: OTLP endpoint URL
    - OTEL_EXPORTER_OTLP_HEADERS: Authentication headers (e.g., "Authorization=Bearer token")
    - And many others as defined in the OpenTelemetry specification

    Additionally, the following xAI SDK specific environment variables are supported:
    - XAI_SDK_DISABLE_TRACING: Disables all tracing if set to "1" or "true"
    - XAI_SDK_DISABLE_SENSITIVE_TELEMETRY_ATTRIBUTES: Disables collection of sensitive attributes
      (user inputs, AI responses, prompts) in traces if set to "1" or "true"

    Examples:
        Basic setup with console output for development:
        ```python
        from xai_sdk import Client
        from xai_sdk.chat import user
        from xai_sdk.telemetry import Telemetry

        # Initialize telemetry with console output
        telemetry = Telemetry()
        telemetry.setup_console_exporter()

        # Now all SDK operations will emit traces to the console

        client = Client()
        chat = client.chat.create(model="grok-3")
        chat.append(user("Hello, how are you?"))
        response = chat.sample()
        ```

        Setup with OTLP exporter for production monitoring:
        ```python
        from xai_sdk import Client
        from xai_sdk.chat import user
        from xai_sdk.telemetry import Telemetry

        # Initialize telemetry with OTLP exporter
        telemetry = Telemetry()
        telemetry.setup_otlp_exporter(
            endpoint="https://your-observability-platform.com/traces",
            headers={"Authorization": "Bearer your-token"}
        )

        # All SDK operations will now send traces to your observability platform
        client = Client()
        chat = client.chat.create(model="grok-3")
        chat.append(user("Hello, how are you?"))
        response = chat.sample()
        ```

        Custom TracerProvider configuration:
        ```python
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.resources import Resource
        from xai_sdk import Client
        from xai_sdk.telemetry import Telemetry

        # Create custom provider with specific configuration
        custom_resource = Resource.create({"service.name": "my-app"})
        custom_provider = TracerProvider(resource=custom_resource)

        # Use custom provider (won't set as global tracer provider)
        telemetry = Telemetry(provider=custom_provider)
        telemetry.setup_otlp_exporter()
        ```
    """

    def __init__(self, provider: Optional["TracerProvider"] = None):  # type: ignore[name-defined]
        """Initialize the Telemetry instance with TracerProvider setup.

        If no provider is given, creates a new TracerProvider with xAI SDK service metadata
        and sets it as the global OpenTelemetry tracer provider. If a provider is provided,
        uses it directly without modifying global state.

        Args:
            provider: Optional TracerProvider instance. If None, a new provider will be
                created automatically with appropriate service name and version metadata,
                and set as the global tracer provider for the process.

        Raises:
            ImportError: If OpenTelemetry SDK is not installed.
        """
        if not OPENTELEMETRY_AVAILABLE:
            raise ImportError(
                "OpenTelemetry SDK is not installed. "
                "Please install it with: pip install xai-sdk[telemetry] or uv add xai-sdk[telemetry]"
            )
        self.provider = provider or self._setup_provider()

    def _setup_provider(self) -> "TracerProvider":  # type: ignore[name-defined]
        """Setup the provider for the tracer."""
        resource = Resource.create(
            attributes={
                SERVICE_NAME: "xai-sdk",
                SERVICE_VERSION: xai_sdk_version,
            }
        )
        self.provider = TracerProvider(resource=resource)
        otel_trace.set_tracer_provider(self.provider)
        return self.provider

    def setup_otlp_exporter(self, **kwargs: Any) -> None:
        """Configure OTLP (OpenTelemetry Protocol) trace exporter for sending telemetry data.

        Sets up an OTLP exporter to send traces to observability platforms like Jaeger,
        Langfuse, etc. The protocol (gRPC or HTTP) is determined by the
        OTEL_EXPORTER_OTLP_PROTOCOL environment variable, defaulting to "http/protobuf".

        Note:
            The OTLP exporter is not available in the Python SDK by default.
            You must install the optional telemetry dependencies to use this feature.
            For HTTP/Protobuf support, install with:
                pip install xai-sdk[telemetry-http] or uv add xai-sdk[telemetry-http]
            For gRPC support, install with:
                pip install xai-sdk[telemetry-grpc] or uv add xai-sdk[telemetry-grpc]

        Args:
            **kwargs: Additional arguments passed to the OTLPSpanExporter constructor.
                Common arguments include:
                - endpoint: OTLP endpoint URL (can also be set via OTEL_EXPORTER_OTLP_ENDPOINT)
                - headers: Authentication headers dict (can also be set via OTEL_EXPORTER_OTLP_HEADERS)
                - timeout: Request timeout in seconds (can also be set via OTEL_EXPORTER_OTLP_TIMEOUT)

        Raises:
            ValueError: If OTEL_EXPORTER_OTLP_PROTOCOL is set to an invalid value.
        """
        protocol = os.getenv("OTEL_EXPORTER_OTLP_PROTOCOL", "http/protobuf").lower()

        if protocol == "grpc":
            try:
                from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter  # type: ignore
            except ImportError as exc:
                raise ImportError("Please install 'xai-sdk[telemetry-grpc]' to use gRPC OTLP exporter.") from exc
        elif protocol == "http/protobuf":
            try:
                from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter  # type: ignore
            except ImportError as exc:
                raise ImportError(
                    "Please install 'xai-sdk[telemetry-http]' to use HTTP/Protobuf OTLP exporter."
                ) from exc
        else:
            raise ValueError(f"Unsupported OTLP protocol: {protocol}. Valid options: 'grpc', 'http/protobuf'.")

        self.provider.add_span_processor(
            BatchSpanProcessor(
                OTLPSpanExporter(
                    **kwargs,
                )
            )
        )

    def setup_console_exporter(self, **kwargs: Any) -> None:
        """Configure console trace exporter for debugging and development.

        Sets up a console exporter that prints trace data to stdout, useful for
        development, debugging, and testing. Traces are formatted as human-readable
        JSON output showing span details, timing, and attributes.

        Args:
            **kwargs: Additional arguments passed to the OpenTelemetry ConsoleSpanExporter constructor.
        """
        self.provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter(**kwargs)))


def get_tracer(name: str) -> Any:
    """Get a tracer for the given name.

    If OpenTelemetry is not installed or if the XAI_SDK_DISABLE_TRACING environment variable
    is set to "1" or "true", returns a no-op tracer that silently ignores all tracing calls.
    This allows you to selectively disable xAI SDK related tracing.

    Args:
        name: The name of the tracer (typically __name__ of the calling module).

    Returns:
        A tracer instance (either OpenTelemetry tracer or no-op tracer).
    """
    if not OPENTELEMETRY_AVAILABLE:
        return _NoOpTracer()

    if os.getenv("XAI_SDK_DISABLE_TRACING", "0").lower() in ["1", "true"]:
        return otel_trace.NoOpTracer()

    return otel_trace.get_tracer(name)


def should_disable_sensitive_attributes() -> bool:
    """Check if sensitive attributes should be disabled in telemetry.

    Returns True if XAI_SDK_DISABLE_SENSITIVE_TELEMETRY_ATTRIBUTES is set to "1" or "true".
    """
    return os.getenv("XAI_SDK_DISABLE_SENSITIVE_TELEMETRY_ATTRIBUTES", "0").lower() in ["1", "true"]
