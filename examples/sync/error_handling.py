"""Example demonstrating comprehensive error handling for the xAI SDK.

This module shows how to catch and handle SDK exceptions, including:
- Catching specific exception types for targeted error handling
- Using the base XAIError to catch all SDK errors
- Accessing error metadata (request IDs, gRPC codes)
- Implementing retry logic with exponential backoff for rate limits
- Best practices for production error handling
"""

import random
import time
from typing import Sequence

from absl import app, flags

import xai_sdk
from xai_sdk import Client
from xai_sdk.chat import user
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
)

DEMO_MODE = flags.DEFINE_bool(
    "demo_mode",
    True,
    "Run in demo mode (simulates errors instead of making real API calls).",
)


def handle_specific_exceptions(client: Client) -> None:
    """Demonstrate catching specific exception types.

    This pattern is useful when you need different handling logic
    for different error conditions.
    """
    print("\n=== Handling Specific Exceptions ===")

    try:
        chat = client.chat.create(model="grok-3", messages=[user("Hello!")])
        response = chat.sample()
        print(f"Response: {response.content}")

    except XAIAuthenticationError as e:
        # API key is invalid or expired
        print(f"Authentication failed: {e.message}")
        print("Action: Check your XAI_API_KEY environment variable")
        if e.request_id:
            print(f"Request ID for support: {e.request_id}")

    except XAIPermissionDeniedError as e:
        # Valid API key but insufficient permissions
        print(f"Permission denied: {e.message}")
        print("Action: Verify your API key has access to this resource")

    except XAIRateLimitError as e:
        # Too many requests
        print(f"Rate limit exceeded: {e.message}")
        print("Action: Implement backoff and retry logic")
        if e.grpc_metadata:
            print(f"Metadata: {e.grpc_metadata}")

    except XAIValidationError as e:
        # Invalid request parameters
        print(f"Validation error: {e.message}")
        print("Action: Check request parameters for correctness")

    except XAINotFoundError as e:
        # Resource doesn't exist
        print(f"Resource not found: {e.message}")
        print("Action: Verify the resource ID exists")

    except XAITimeoutError as e:
        # Request took too long
        print(f"Request timed out: {e.message}")
        print("Action: Retry with increased timeout or smaller request")

    except XAIServiceError as e:
        # Server-side error
        print(f"Service error: {e.message}")
        print("Action: Retry the request after a brief delay")
        if e.grpc_code:
            print(f"gRPC status code: {e.grpc_code}")


def handle_all_sdk_errors(client: Client) -> None:
    """Demonstrate catching all SDK errors with the base exception.

    This pattern is useful when you want uniform handling for all
    SDK-related errors, or as a fallback after specific handlers.
    """
    print("\n=== Handling All SDK Errors ===")

    try:
        chat = client.chat.create(model="grok-3", messages=[user("Hello!")])
        response = chat.sample()
        print(f"Response: {response.content}")

    except XAIError as e:
        # Catch any SDK error
        print(f"SDK error occurred: {type(e).__name__}")
        print(f"Message: {e.message}")

        # Access available metadata
        if e.request_id:
            print(f"Request ID: {e.request_id}")
        if e.grpc_code:
            print(f"gRPC code: {e.grpc_code}")
        if e.grpc_metadata:
            print(f"Full metadata: {e.grpc_metadata}")


def retry_with_exponential_backoff(
    client: Client,
    max_retries: int = 5,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
) -> str | None:
    """Demonstrate retry logic with exponential backoff for rate limits.

    This is the recommended pattern for handling rate limits in production.

    Args:
        client: The xAI SDK client.
        max_retries: Maximum number of retry attempts.
        base_delay: Initial delay in seconds.
        max_delay: Maximum delay between retries in seconds.

    Returns:
        The response content if successful, None otherwise.
    """
    print("\n=== Retry with Exponential Backoff ===")

    for attempt in range(max_retries + 1):
        try:
            chat = client.chat.create(model="grok-3", messages=[user("Hello!")])
            response = chat.sample()
            print(f"Success on attempt {attempt + 1}")
            return response.content

        except XAIRateLimitError as e:
            if attempt == max_retries:
                print(f"Max retries ({max_retries}) exceeded")
                raise

            # Calculate delay with exponential backoff and jitter
            delay = min(base_delay * (2**attempt), max_delay)
            jitter = random.uniform(0, delay * 0.1)  # Add 0-10% jitter
            total_delay = delay + jitter

            print(f"Rate limited on attempt {attempt + 1}: {e.message}")
            print(f"Retrying in {total_delay:.2f} seconds...")
            time.sleep(total_delay)

        except XAIServiceError as e:
            # Also retry on transient service errors
            if attempt == max_retries:
                print(f"Max retries ({max_retries}) exceeded")
                raise

            delay = min(base_delay * (2**attempt), max_delay)
            print(f"Service error on attempt {attempt + 1}: {e.message}")
            print(f"Retrying in {delay:.2f} seconds...")
            time.sleep(delay)

    return None


def handle_deferred_request_errors(client: Client) -> None:
    """Demonstrate handling errors specific to deferred (async) requests.

    Deferred requests can have additional error conditions related to
    polling and request expiration.
    """
    print("\n=== Handling Deferred Request Errors ===")

    try:
        # Create a deferred chat request
        chat = client.chat.create(model="grok-3", messages=[user("Hello!")])
        deferred = chat.sample_deferred()

        # Poll for the result (may timeout)
        response = deferred.result(poll_timeout=30.0)
        print(f"Response: {response.content}")

    except XAIPollingTimeoutError as e:
        # Client-side polling timed out, but server may still be processing
        print(f"Polling timeout: {e.message}")
        print("Action: The request may still complete on the server")
        print("Consider increasing poll_timeout or checking request status later")

    except XAIRequestExpiredError as e:
        # Server-side timeout, request is no longer available
        print(f"Request expired: {e.message}")
        print("Action: Submit a new request with a longer timeout")

    except XAITimeoutError as e:
        # General timeout (could be during initial submission)
        print(f"Timeout error: {e.message}")


def handle_file_operation_errors(client: Client) -> None:
    """Demonstrate handling errors for file operations.

    File operations have specific error patterns, especially for
    not-found errors when working with file IDs.
    """
    print("\n=== Handling File Operation Errors ===")

    try:
        # Attempt to get a non-existent file
        file = client.files.get("non-existent-file-id")
        print(f"File: {file.filename}")

    except XAINotFoundError as e:
        print(f"File not found: {e.message}")
        print("Action: Verify the file ID is correct and the file hasn't been deleted")

    except XAIPermissionDeniedError as e:
        print(f"Cannot access file: {e.message}")
        print("Action: Verify you have permission to access this file")


def layered_exception_handling(client: Client) -> None:
    """Demonstrate layered exception handling with specific and general handlers.

    This pattern combines specific handlers for recoverable errors with
    a general handler for unexpected errors.
    """
    print("\n=== Layered Exception Handling ===")

    try:
        chat = client.chat.create(model="grok-3", messages=[user("Hello!")])
        response = chat.sample()
        print(f"Response: {response.content}")

    except XAIRateLimitError:
        # Recoverable: implement retry logic
        print("Rate limited - would retry with backoff")

    except XAIValidationError as e:
        # Not recoverable without fixing the request
        print(f"Invalid request: {e.message}")
        raise  # Re-raise to signal caller

    except XAIAuthenticationError:
        # Not recoverable at runtime
        print("Authentication failed - check API key configuration")
        raise

    except XAIError as e:
        # Catch-all for other SDK errors
        print(f"Unexpected SDK error: {type(e).__name__}: {e.message}")
        # Log for investigation but may be able to continue
        if e.request_id:
            print(f"Request ID for debugging: {e.request_id}")


def demonstrate_error_metadata(client: Client) -> None:
    """Show how to access and use error metadata for debugging.

    Error metadata is valuable for:
    - Debugging issues with xAI support
    - Monitoring and alerting
    - Logging for later analysis
    """
    print("\n=== Error Metadata Access ===")

    try:
        chat = client.chat.create(model="grok-3", messages=[user("Hello!")])
        response = chat.sample()
        print(f"Response: {response.content}")

    except XAIError as e:
        # Standard error information
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {e.message}")

        # gRPC-specific metadata
        if e.grpc_code:
            print(f"gRPC status code: {e.grpc_code}")
            print(f"gRPC code name: {e.grpc_code.name}")

        # Request tracking
        if e.request_id:
            print(f"Request ID: {e.request_id}")
            print("(Include this ID when contacting xAI support)")

        # Additional metadata from gRPC response
        if e.grpc_metadata:
            print("Additional metadata:")
            for key, value in e.grpc_metadata.items():
                print(f"  {key}: {value}")


# Demo mode implementations that simulate errors without API calls


def _simulate_authentication_error() -> None:
    """Simulate an authentication error for demo purposes."""
    raise XAIAuthenticationError(
        "Invalid API key",
        grpc_code=None,
        grpc_metadata={"x-request-id": "demo-req-001"},
    )


def _simulate_rate_limit_error() -> None:
    """Simulate a rate limit error for demo purposes."""
    raise XAIRateLimitError(
        "Rate limit exceeded: 100 requests per minute",
        grpc_code=None,
        grpc_metadata={
            "x-request-id": "demo-req-002",
            "x-rate-limit-remaining": "0",
            "x-rate-limit-reset": "60",
        },
    )


def _simulate_not_found_error() -> None:
    """Simulate a not found error for demo purposes."""
    raise XAINotFoundError(
        "File not found: non-existent-file-id",
        grpc_code=None,
        grpc_metadata={"x-request-id": "demo-req-003"},
    )


def run_demo_mode() -> None:
    """Run demonstrations using simulated errors (no API calls)."""
    print("Running in DEMO MODE (simulating errors, no API calls)")
    print("=" * 60)

    # Demo 1: Authentication error
    print("\n--- Demo: Authentication Error ---")
    try:
        _simulate_authentication_error()
    except XAIAuthenticationError as e:
        print(f"Caught XAIAuthenticationError: {e.message}")
        print(f"Request ID: {e.request_id}")

    # Demo 2: Rate limit error
    print("\n--- Demo: Rate Limit Error ---")
    try:
        _simulate_rate_limit_error()
    except XAIRateLimitError as e:
        print(f"Caught XAIRateLimitError: {e.message}")
        print(f"Metadata: {e.grpc_metadata}")

    # Demo 3: Not found error
    print("\n--- Demo: Not Found Error ---")
    try:
        _simulate_not_found_error()
    except XAINotFoundError as e:
        print(f"Caught XAINotFoundError: {e.message}")

    # Demo 4: Catching as base class
    print("\n--- Demo: Catching as XAIError Base Class ---")
    try:
        _simulate_rate_limit_error()
    except XAIError as e:
        print(f"Caught as XAIError: {type(e).__name__}")
        print(f"Message: {e.message}")

    # Demo 5: Exception hierarchy
    print("\n--- Demo: Exception Hierarchy ---")
    print("All SDK exceptions inherit from XAIError:")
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
        print(f"  - {exc_class.__name__}")

    print("\n" + "=" * 60)
    print("Demo complete! Run with --nodemo_mode to use real API calls.")


def main(argv: Sequence[str]) -> None:
    if len(argv) > 1:
        raise app.UsageError("Unexpected command line arguments.")

    if DEMO_MODE.value:
        run_demo_mode()
        return

    # Real API mode
    print("Running with real API calls")
    print("=" * 60)

    client = xai_sdk.Client()

    # Run each demonstration
    # Note: These examples may not trigger actual errors unless
    # specific conditions are met (e.g., invalid API key, rate limits)

    handle_specific_exceptions(client)
    handle_all_sdk_errors(client)
    handle_deferred_request_errors(client)
    handle_file_operation_errors(client)
    layered_exception_handling(client)
    demonstrate_error_metadata(client)

    # The retry example is commented out by default as it makes
    # multiple API calls and includes sleep delays
    # retry_with_exponential_backoff(client)

    print("\n" + "=" * 60)
    print("All examples completed!")


if __name__ == "__main__":
    app.run(main)
