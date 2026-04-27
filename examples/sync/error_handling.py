"""Example demonstrating error handling with the xAI SDK.

This example shows how to catch and handle different error types
that may occur when using the SDK.
"""
import os
from xai_sdk import Client
from xai_sdk.exceptions import (
    XAIError,
    XAIAuthenticationError,
    XAIRateLimitError,
    XAIValidationError,
    XAITimeoutError,
)


def main():
    client = Client(api_key=os.getenv("XAI_API_KEY"))

    try:
        chat = client.chat.create("grok-3")
        response = chat.sample()
        print(response.content)
    except XAIAuthenticationError as e:
        print(f"Authentication failed: {e}")
        print("Check your API key is valid and not expired.")
    except XAIRateLimitError as e:
        print(f"Rate limit exceeded: {e}")
        print("Wait and retry with exponential backoff.")
    except XAIValidationError as e:
        print(f"Invalid request: {e}")
        print("Check your request parameters.")
    except XAITimeoutError as e:
        print(f"Request timed out: {e}")
        print("Consider increasing the timeout or retrying.")
    except XAIError as e:
        print(f"SDK error: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    main()
