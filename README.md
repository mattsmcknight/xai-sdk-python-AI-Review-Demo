# xAI Python SDK - AI Code Review Demo

This repository demonstrates an AI-powered code review system applied to xAI's official Python SDK.

## About This Demo

The `AI-Code-Review/` directory contains a comprehensive best practices analysis of the xAI Python SDK codebase, generated entirely by an automated AI code review pipeline. This showcases the capability to produce detailed, actionable engineering reports at scale.

### What's Included

- **Executive Summary** - High-level findings with severity ratings and prioritized recommendations
- **Domain-Specific Reports** - Deep analysis across 7 areas: code quality, error handling, API design, testing, documentation, security, and Python practices
- **Actionable Findings** - 129 specific observations with file locations, code examples, and remediation guidance

### Key Capabilities Demonstrated

- Systematic codebase analysis with consistent methodology
- Severity classification (Critical/High/Medium/Low)
- Concrete recommendations with code examples
- Professional deliverable formatting suitable for stakeholder review

## Automated Implementation

Beyond analysis, the AI infrastructure can also implement the recommended changes. The `now-use-the-AI-to-build-the-changes` branch demonstrates this capability with 16 tasks executed automatically:

**Phase 1 - Quick Wins (9 tasks):**
- Bug fixes (BaseException catch, parameter ordering)
- Configuration corrections (coverage paths, timeout documentation)
- API improvements (`__all__` declarations, naming collision resolution)
- Security enhancements (insecure channel warnings)

**Phase 2 - Exception Architecture (7 tasks):**
- Custom exception hierarchy (`XAIError`, `XAIRateLimitError`, etc.)
- gRPC error translation interceptors
- Enhanced error messages with actionable guidance
- Error handling documentation and examples

**Result:** 19 files changed, +389/-36 lines, ready for PR review.

This demonstrates the full pipeline: automated analysis produces findings, which are then automatically implemented as production-ready code changes.

## Optional Dependencies

The xAI SDK provides optional extras for specific functionality. Install these based on your needs:

| Extra | Command | Use Case |
|-------|---------|----------|
| `telemetry-http` | `pip install xai-sdk[telemetry-http]` | HTTP-based OTLP trace export |
| `telemetry-grpc` | `pip install xai-sdk[telemetry-grpc]` | gRPC-based OTLP trace export |

**Using uv:**

```bash
# HTTP OTLP export
uv add xai-sdk[telemetry-http]

# gRPC OTLP export
uv add xai-sdk[telemetry-grpc]
```

These extras are required only when using the telemetry features. The core SDK functionality works without any optional dependencies.

## Error Handling

The xAI SDK provides a comprehensive exception hierarchy for handling API errors. When using the synchronous client (`Client`), raw gRPC errors are of type `grpc.RpcError`, while the asynchronous client (`AsyncClient`) raises `grpc.aio.AioRpcError`. The SDK also provides typed exception classes that wrap these for easier handling.

### Error Reference Table

| gRPC Status Code | SDK Exception | Handling Guidance | Retry Strategy |
|------------------|---------------|-------------------|----------------|
| `UNAUTHENTICATED` | `XAIAuthenticationError` | Verify `XAI_API_KEY` environment variable is set correctly. Check for expired or revoked keys. | Do not retry - fix authentication first. |
| `PERMISSION_DENIED` | `XAIPermissionDeniedError` | Check API key permissions in your xAI dashboard. Verify the key has access to the requested model/feature. | Do not retry - requires permission changes. |
| `INVALID_ARGUMENT` | `XAIValidationError` | Validate request parameters before sending. Check model name, message format, and parameter types. | Do not retry - fix the request parameters first. |
| `NOT_FOUND` | `XAINotFoundError` | Verify the model name or resource ID exists. Use `client.models.list()` to see available models. | Do not retry - verify the resource exists first. |
| `RESOURCE_EXHAUSTED` | `XAIRateLimitError` | Implement rate limiting in your application. Check metadata for rate limit info. | Retry with exponential backoff starting at 1s. Add `RESOURCE_EXHAUSTED` to custom `retryableStatusCodes`. |
| `DEADLINE_EXCEEDED` | `XAITimeoutError` | Increase timeout via `Client(timeout=seconds)`. For long operations, consider deferred/async patterns. | Retry once with increased timeout. Consider smaller requests. |
| `INTERNAL` | `XAIServiceError` | Log the error with `request_id` from exception metadata for support investigation. | Retry with exponential backoff (3-5 attempts, starting at 0.5s). |
| `UNAVAILABLE` | `XAIServiceError` | Usually transient. The SDK auto-retries this error by default (5 attempts, 0.1s-1s backoff). | SDK handles automatically. For custom policies, see Retry Configuration. |
| `DATA_LOSS` | `XAIError` | Verify image URLs are publicly accessible and not expired. Consider base64-encoded images. | Do not retry with same URL - verify URL accessibility first. |
| `UNKNOWN` | `XAIServiceError` | Log the error with full details including `request_id` for support. | Retry with exponential backoff (1-2 attempts). If persistent, contact support. |

### Error Handling Example

```python
from xai_sdk import Client
from xai_sdk.exceptions import (
    XAIError,
    XAIAuthenticationError,
    XAIRateLimitError,
    XAIValidationError,
    XAITimeoutError,
    XAIServiceError,
)
import time

client = Client()

def make_request_with_retry(prompt: str, max_retries: int = 3):
    """Make a request with appropriate retry logic per error type."""
    for attempt in range(max_retries):
        try:
            chat = client.chat.create(model="grok-3")
            chat.append({"role": "user", "content": prompt})
            return chat.sample()

        except XAIRateLimitError as e:
            # Exponential backoff for rate limits
            wait_time = (2 ** attempt) * 1.0
            print(f"Rate limited (request_id: {e.request_id}). Waiting {wait_time}s...")
            time.sleep(wait_time)

        except XAIServiceError as e:
            # Retry transient server errors with backoff
            if attempt < max_retries - 1:
                wait_time = 0.5 * (attempt + 1)
                print(f"Service error (request_id: {e.request_id}). Retrying in {wait_time}s...")
                time.sleep(wait_time)
                continue
            raise

        except (XAIAuthenticationError, XAIValidationError, XAITimeoutError):
            # Don't retry - these require fixes, not retries
            raise

    raise XAIError("Max retries exceeded")
```

### Custom Retry Configuration

For fine-grained control over retry behavior, configure the gRPC service policy:

```python
import json
from xai_sdk import Client

retry_policy = json.dumps({
    "methodConfig": [{
        "name": [{}],
        "retryPolicy": {
            "maxAttempts": 5,
            "initialBackoff": "0.5s",
            "maxBackoff": "5s",
            "backoffMultiplier": 2.0,
            "retryableStatusCodes": ["UNAVAILABLE", "RESOURCE_EXHAUSTED"]
        }
    }]
})

client = Client(channel_options=[("grpc.service_config", retry_policy)])
```

## Original Repository

This is a fork of [xai-org/xai-sdk-python](https://github.com/xai-org/xai-sdk-python). See `original-README.md` for the original SDK documentation.

## Contact

For inquiries about the AI code review infrastructure, please reach out directly.
