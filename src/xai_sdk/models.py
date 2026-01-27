"""Models module for querying available xAI models and their metadata.

This module provides the base client for the Models API, which allows you to:
- List all available language models (e.g., grok-3, grok-2)
- List all available embedding models
- List all available image generation models
- Retrieve detailed metadata for a specific model by name

Model metadata includes information such as:
- Model name and aliases
- Version information
- Input/output modalities (text, image, embedding)
- Pricing information (token prices, search prices)
- Maximum prompt length
- Creation timestamp
- System fingerprint

Example usage (synchronous):
    ```python
    from xai_sdk import Client

    client = Client()

    # List all language models available to your API key
    models = client.models.list_language_models()
    for model in models:
        print(f"{model.name}: {model.aliases}")

    # Get details for a specific model
    grok = client.models.get_language_model("grok-3-latest")
    print(f"Max prompt length: {grok.max_prompt_length}")

    # List embedding models
    embedding_models = client.models.list_embedding_models()

    # List image generation models
    image_models = client.models.list_image_generation_models()
    ```

Example usage (asynchronous):
    ```python
    import asyncio
    from xai_sdk import AsyncClient

    async def main():
        client = AsyncClient()

        # List all language models
        models = await client.models.list_language_models()
        for model in models:
            print(f"{model.name}: {model.aliases}")

        # Get a specific model
        grok = await client.models.get_language_model("grok-3-latest")
        print(f"Version: {grok.version}")

    asyncio.run(main())
    ```

Note:
    The models available depend on the API key used to instantiate the client.
    Different API keys may have access to different sets of models based on
    team permissions and subscriptions.
"""
from __future__ import annotations

import grpc

from .proto import models_pb2_grpc


class BaseClient:
    """Base Client for interacting with the Models API.

    This class provides the foundation for both synchronous and asynchronous
    clients that query model metadata from the xAI API. It initializes the
    gRPC stub used to communicate with the Models service.

    The Models API provides read-only access to model information. Use this
    to discover which models are available, check their capabilities, and
    retrieve pricing information.

    Available model types:
        - Language models: For chat completions and text generation (e.g., grok-3)
        - Embedding models: For generating text embeddings
        - Image generation models: For creating images from text prompts

    Attributes:
        _stub: The gRPC stub for the Models service.

    See Also:
        - `xai_sdk.sync.models.Client`: Synchronous client implementation
        - `xai_sdk.aio.models.Client`: Asynchronous client implementation
    """

    _stub: models_pb2_grpc.ModelsStub

    def __init__(self, channel: grpc.Channel | grpc.aio.Channel):
        """Creates a new client based on a gRPC channel.

        Args:
            channel: A gRPC channel (synchronous or asynchronous) connected to
                the xAI API server. This is typically created and managed by
                the top-level Client or AsyncClient class.
        """
        self._stub = models_pb2_grpc.ModelsStub(channel)
