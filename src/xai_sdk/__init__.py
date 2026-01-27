"""xAI SDK - Python client library for the xAI API.

This package provides both synchronous and asynchronous clients for interacting
with xAI's Grok language models, including chat completions, image generation,
batch processing, and more.

Quick Start
-----------

1. Set your API key as an environment variable::

    export XAI_API_KEY="your-api-key"

2. Basic chat completion example::

    from xai_sdk import Client
    from xai_sdk.chat import user

    # Create client (uses XAI_API_KEY environment variable)
    with Client() as client:
        # Create a chat session with a model
        chat = client.chat.create(model="grok-3")

        # Add a user message
        chat.append(user("Hello! What can you help me with today?"))

        # Get a response
        response = chat.sample()
        print(response.content)

3. Streaming responses::

    from xai_sdk import Client
    from xai_sdk.chat import user

    with Client() as client:
        chat = client.chat.create(model="grok-3")
        chat.append(user("Tell me a short story."))

        # Stream the response
        for response, chunk in chat.stream():
            print(chunk.content, end="", flush=True)

4. Async usage::

    import asyncio
    from xai_sdk import AsyncClient
    from xai_sdk.chat import user

    async def main():
        async with AsyncClient() as client:
            chat = client.chat.create(model="grok-3")
            chat.append(user("What is the meaning of life?"))
            response = await chat.sample()
            print(response.content)

    asyncio.run(main())

Available Clients
-----------------
- ``Client``: Synchronous client for blocking operations
- ``AsyncClient``: Asynchronous client for async/await patterns

Client Sub-modules
------------------
Both clients provide access to these sub-modules:

- ``chat``: Chat completions and conversations
- ``image``: Image generation
- ``batch``: Batch processing operations
- ``models``: Model listing and information
- ``files``: File upload and management
- ``collections``: Document collections
- ``tokenize``: Text tokenization

For more information, visit https://docs.x.ai
"""

from . import aio, sync
from .__about__ import __version__
from .aio.client import Client as AsyncClient
from .exceptions import (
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
from .sync.client import Client

__all__ = [
    "AsyncClient",
    "Client",
    "__version__",
    "aio",
    "sync",
    "XAIError",
    "XAIAuthenticationError",
    "XAINotFoundError",
    "XAIPermissionDeniedError",
    "XAIPollingTimeoutError",
    "XAIRateLimitError",
    "XAIRequestExpiredError",
    "XAIServiceError",
    "XAITimeoutError",
    "XAIValidationError",
    "translate_grpc_error",
]
