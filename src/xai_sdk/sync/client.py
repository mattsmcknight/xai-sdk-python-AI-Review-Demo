import os
import warnings
from typing import Any, Optional, Sequence

import grpc

from ..client import (
    BaseClient,
    create_channel_credentials,
)
from ..interceptors import AuthInterceptor, TimeoutInterceptor
from . import auth, batch, chat, collections, files, image, models, tokenizer


class Client(BaseClient):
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
        api_key = api_key or os.getenv("XAI_API_KEY")
        if not api_key:
            raise ValueError(
                "xAI API key not found. "
                "Either pass 'api_key' to the Client constructor or set the XAI_API_KEY environment variable. "
                "You can obtain an API key from the xAI console at https://console.x.ai"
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
        """Creates a gRPC channel with authentication and timeout.

        Delegates to _make_secure_channel or _make_insecure_channel based on
        the use_insecure_channel flag to keep channel creation logic separated.
        """
        if use_insecure_channel:
            return self._make_insecure_channel(api_key, api_host, metadata, channel_options, timeout)
        return self._make_secure_channel(api_key, api_host, metadata, channel_options, timeout)

    def _make_secure_channel(
        self,
        api_key: str,
        api_host: str,
        metadata: Optional[tuple[tuple[str, str], ...]],
        channel_options: Sequence[tuple[str, Any]],
        timeout: float,
    ) -> grpc.Channel:
        """Creates a secure gRPC channel with TLS credentials."""
        timeout_interceptor = TimeoutInterceptor(timeout)
        credentials = create_channel_credentials(api_key, api_host, metadata)
        channel = grpc.secure_channel(api_host, credentials, options=channel_options)
        return grpc.intercept_channel(channel, timeout_interceptor)

    def _make_insecure_channel(
        self,
        api_key: str,
        api_host: str,
        metadata: Optional[tuple[tuple[str, str], ...]],
        channel_options: Sequence[tuple[str, Any]],
        timeout: float,
    ) -> grpc.Channel:
        """Creates an insecure gRPC channel for local development/testing."""
        warnings.warn(
            "Using insecure channel: API key will be transmitted in plaintext. "
            "This should only be used for local development or testing.",
            UserWarning,
            stacklevel=5,
        )
        timeout_interceptor = TimeoutInterceptor(timeout)
        channel = grpc.insecure_channel(api_host, options=channel_options)
        return grpc.intercept_channel(channel, AuthInterceptor(api_key, metadata), timeout_interceptor)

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
