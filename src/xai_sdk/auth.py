"""Authentication client for the xAI API.

This module provides the base authentication client for interacting with the
xAI Auth API. The Auth API allows you to introspect API key metadata and
verify credentials.

Available Operations
--------------------
get_api_key_info
    Retrieves metadata about the API key used to authenticate requests.
    Returns information including the key's name, creation time, associated
    user and team, access control lists (ACLs), and status flags.

When to Use
-----------
- **Credential Validation**: Verify that an API key is valid and not blocked
  or disabled before making other API calls.
- **Key Introspection**: Retrieve metadata about the current API key, such as
  its name, owner, or associated team.
- **Access Control Checks**: Inspect the ACLs associated with a key to
  understand what permissions it has.
- **Debugging**: Confirm which API key is being used when troubleshooting
  authentication issues.

Example
-------
Using the synchronous client::

    from xai_sdk.sync import Client

    client = Client()
    key_info = client.auth.get_api_key_info()
    print(f"Using API key: {key_info.name}")
    print(f"Key ID: {key_info.api_key_id}")
    if key_info.disabled:
        print("Warning: This API key is disabled")

Using the asynchronous client::

    from xai_sdk.aio import Client

    async def check_key():
        client = await Client()
        key_info = await client.auth.get_api_key_info()
        return key_info.name
"""
from __future__ import annotations

import grpc

from .proto import auth_pb2_grpc


class BaseClient:
    """Base client for interacting with the Auth API.

    This class provides the foundation for both synchronous and asynchronous
    Auth API clients. It manages the gRPC stub used to communicate with the
    authentication service.

    The Auth API currently supports a single operation:

    - ``get_api_key_info()``: Retrieve metadata about the current API key

    This base class should not be instantiated directly. Instead, use either:

    - :class:`xai_sdk.sync.auth.Client` for synchronous operations
    - :class:`xai_sdk.aio.auth.Client` for asynchronous operations

    Attributes:
        _stub: The gRPC stub for making Auth API calls.
    """

    _stub: auth_pb2_grpc.AuthStub

    def __init__(self, channel: grpc.Channel | grpc.aio.Channel):
        """Create a new Auth client from a gRPC channel.

        Args:
            channel: A gRPC channel (synchronous or asynchronous) connected
                to the xAI API server. The channel should already have
                authentication credentials configured.
        """
        self._stub = auth_pb2_grpc.AuthStub(channel)
