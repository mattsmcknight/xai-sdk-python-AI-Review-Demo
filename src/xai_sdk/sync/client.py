import os
from typing import Any, Optional, Sequence

import grpc

from ..client import (
    BaseApiClient,
    create_channel_credentials,
)
from ..interceptors import (
    AuthInterceptor,
    ErrorTranslationInterceptor,
    ErrorTranslationStreamInterceptor,
    TimeoutInterceptor,
)
from . import auth, batch, chat, collections, files, image, models, tokenizer


class Client(BaseApiClient):
    """Synchronous client for connecting to the xAI API."""

    auth: "auth.Client"
    batch: "batch.Client"
    chat: "chat.Client"
    collections: "collections.Client"
    files: "files.Client"
    image: "image.Client"
    models: "models.Client"
    tokenize: "tokenizer.Client"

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
        """Creates the channel and sets up the sub-client."""
        if use_insecure_channel:
            import warnings
            warnings.warn(
                "Using insecure channel: API keys will be transmitted in PLAINTEXT. "
                "Only use for local development with trusted networks.",
                UserWarning,
                stacklevel=2,
            )
        api_key = api_key or os.getenv("XAI_API_KEY")
        if not api_key:
            raise ValueError(
                "xAI API key not found. Set the XAI_API_KEY environment variable or pass "
                "api_key='your-key' to the Client constructor. "
                "API keys can be created at: https://console.x.ai"
            )
        self._api_channel = self._make_grpc_channel(
            api_key,
            api_host,
            metadata,
            channel_options,
            timeout,
            use_insecure_channel,
        )

        # Management channel is optional, we perform further checks in the collections client
        management_api_key = management_api_key or os.getenv("XAI_MANAGEMENT_KEY")
        self._management_channel = (
            self._make_grpc_channel(
                management_api_key,
                management_api_host,
                metadata,
                channel_options,
                timeout,
                use_insecure_channel,
            )
            if management_api_key
            else None
        )

        self.auth = auth.Client(self._api_channel)
        self.batch = batch.Client(self._api_channel)
        self.chat = chat.Client(self._api_channel)
        self.collections = collections.Client(self._api_channel, self._management_channel)
        self.files = files.Client(self._api_channel)
        self.image = image.Client(self._api_channel)
        self.models = models.Client(self._api_channel)
        self.tokenize = tokenizer.Client(self._api_channel)

    def _make_grpc_channel(
        self,
        api_key: str,
        api_host: str,
        metadata: Optional[tuple[tuple[str, str], ...]],
        channel_options: Sequence[tuple[str, Any]],
        timeout: float,
        use_insecure_channel: bool,  # noqa: FBT001
    ) -> grpc.Channel:
        """Creates a gRPC channel with authentication and timeout."""
        timeout_interceptor = TimeoutInterceptor(timeout)
        error_interceptor = ErrorTranslationInterceptor()
        error_stream_interceptor = ErrorTranslationStreamInterceptor()
        if use_insecure_channel:
            channel = grpc.insecure_channel(api_host, options=channel_options)
            channel = grpc.intercept_channel(
                channel,
                AuthInterceptor(api_key, metadata),
                timeout_interceptor,
                error_interceptor,
                error_stream_interceptor,
            )
        else:
            credentials = create_channel_credentials(api_key, api_host, metadata)
            channel = grpc.secure_channel(api_host, credentials, options=channel_options)
            channel = grpc.intercept_channel(
                channel,
                timeout_interceptor,
                error_interceptor,
                error_stream_interceptor,
            )
        return channel

    def close(self) -> None:
        """Close method to properly clean up gRPC channels."""
        if self._management_channel is not None:
            self._management_channel.close()

        if self._api_channel is not None:
            self._api_channel.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit with cleanup."""
        self.close()
