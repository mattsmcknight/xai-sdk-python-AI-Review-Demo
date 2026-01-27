"""Sync-specific pytest fixtures for xai-sdk tests.

This module provides fixtures specific to synchronous (blocking) client tests.
It builds on the root-level conftest.py fixtures and creates sync Client instances.
"""

import pytest

from xai_sdk import Client

from .. import server


# =============================================================================
# Sync Client Fixtures
# =============================================================================


@pytest.fixture(scope="session")
def sync_client(test_server_port):
    """Create a sync Client connected to the test server.

    This fixture creates a synchronous xAI SDK Client configured to
    communicate with the test server. It is session-scoped for efficiency.

    Args:
        test_server_port: The port fixture from the root conftest.

    Yields:
        Client: A configured sync client instance.
    """
    yield Client(api_key=server.API_KEY, api_host=f"localhost:{test_server_port}")


@pytest.fixture(scope="session")
def sync_unified_client(test_server_port, test_management_server_port):
    """Create a sync Client with both main and management API access.

    This fixture creates a Client configured for both the main xAI API
    and the management API, useful for tests that need to interact with
    both endpoints.

    Args:
        test_server_port: The port fixture for the main test server.
        test_management_server_port: The port fixture for the management server.

    Yields:
        Client: A configured sync client with both API endpoints.
    """
    yield Client(
        api_key=server.API_KEY,
        api_host=f"localhost:{test_server_port}",
        management_api_key=server.MANAGEMENT_API_KEY,
        management_api_host=f"localhost:{test_management_server_port}",
    )


@pytest.fixture(scope="session")
def sync_client_with_shared_store(test_server_port_with_shared_store):
    """Create a sync Client with a shared in-memory store backend.

    Use this fixture when tests need to coordinate state between
    the main API and management API.

    Args:
        test_server_port_with_shared_store: Port for server with shared store.

    Yields:
        Client: A configured sync client instance.
    """
    yield Client(
        api_key=server.API_KEY,
        api_host=f"localhost:{test_server_port_with_shared_store}",
    )


@pytest.fixture(scope="session")
def sync_unified_client_with_shared_store(
    test_server_port_with_shared_store, test_management_server_port_with_shared_store
):
    """Create a unified sync Client with shared store for both servers.

    This fixture creates a Client where both the main server and management
    server share the same in-memory store, allowing coordinated state
    (e.g., files uploaded via one API can be referenced in the other).

    Args:
        test_server_port_with_shared_store: Port for main server with shared store.
        test_management_server_port_with_shared_store: Port for management server.

    Yields:
        Client: A configured sync client with shared backend state.
    """
    yield Client(
        api_key=server.API_KEY,
        api_host=f"localhost:{test_server_port_with_shared_store}",
        management_api_key=server.MANAGEMENT_API_KEY,
        management_api_host=f"localhost:{test_management_server_port_with_shared_store}",
    )


# =============================================================================
# Convenience Aliases (for backward compatibility)
# =============================================================================


@pytest.fixture(scope="session")
def test_client(test_server_port):
    """Alias for sync_client using the common 'test_client' naming pattern.

    This fixture provides backward compatibility with test files that use
    the 'test_client' naming convention.

    Args:
        test_server_port: The port fixture from the root conftest.

    Yields:
        Client: A configured sync client instance.
    """
    yield Client(api_key=server.API_KEY, api_host=f"localhost:{test_server_port}")


@pytest.fixture(scope="session")
def client(test_server_port):
    """Alias for sync_client using the common 'client' naming pattern.

    This fixture provides backward compatibility with test files that use
    the 'client' naming convention.

    Args:
        test_server_port: The port fixture from the root conftest.

    Yields:
        Client: A configured sync client instance.
    """
    yield Client(api_key=server.API_KEY, api_host=f"localhost:{test_server_port}")
