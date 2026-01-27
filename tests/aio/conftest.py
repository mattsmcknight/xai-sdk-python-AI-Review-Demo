"""Async-specific pytest fixtures for xai-sdk tests.

This module provides fixtures specific to asynchronous client tests.
It builds on the root-level conftest.py fixtures and creates AsyncClient instances.

Note: Async fixtures use pytest_asyncio.fixture decorator and tests should use
@pytest.mark.asyncio(loop_scope="session") for session-scoped async fixtures.
"""

import pytest
import pytest_asyncio

from xai_sdk import AsyncClient

from .. import server


# =============================================================================
# Async Client Fixtures
# =============================================================================


@pytest_asyncio.fixture(scope="session")
async def async_client(test_server_port):
    """Create an async Client connected to the test server.

    This fixture creates an asynchronous xAI SDK AsyncClient configured to
    communicate with the test server. It is session-scoped for efficiency.

    Args:
        test_server_port: The port fixture from the root conftest.

    Yields:
        AsyncClient: A configured async client instance.
    """
    yield AsyncClient(api_key=server.API_KEY, api_host=f"localhost:{test_server_port}")


@pytest_asyncio.fixture(scope="session")
async def async_unified_client(test_server_port, test_management_server_port):
    """Create an async Client with both main and management API access.

    This fixture creates an AsyncClient configured for both the main xAI API
    and the management API, useful for tests that need to interact with
    both endpoints.

    Args:
        test_server_port: The port fixture for the main test server.
        test_management_server_port: The port fixture for the management server.

    Yields:
        AsyncClient: A configured async client with both API endpoints.
    """
    yield AsyncClient(
        api_key=server.API_KEY,
        api_host=f"localhost:{test_server_port}",
        management_api_key=server.MANAGEMENT_API_KEY,
        management_api_host=f"localhost:{test_management_server_port}",
    )


@pytest_asyncio.fixture(scope="session")
async def async_client_with_shared_store(test_server_port_with_shared_store):
    """Create an async Client with a shared in-memory store backend.

    Use this fixture when tests need to coordinate state between
    the main API and management API.

    Args:
        test_server_port_with_shared_store: Port for server with shared store.

    Yields:
        AsyncClient: A configured async client instance.
    """
    yield AsyncClient(
        api_key=server.API_KEY,
        api_host=f"localhost:{test_server_port_with_shared_store}",
    )


@pytest_asyncio.fixture(scope="session")
async def async_unified_client_with_shared_store(
    test_server_port_with_shared_store, test_management_server_port_with_shared_store
):
    """Create a unified async Client with shared store for both servers.

    This fixture creates an AsyncClient where both the main server and management
    server share the same in-memory store, allowing coordinated state
    (e.g., files uploaded via one API can be referenced in the other).

    Args:
        test_server_port_with_shared_store: Port for main server with shared store.
        test_management_server_port_with_shared_store: Port for management server.

    Yields:
        AsyncClient: A configured async client with shared backend state.
    """
    yield AsyncClient(
        api_key=server.API_KEY,
        api_host=f"localhost:{test_server_port_with_shared_store}",
        management_api_key=server.MANAGEMENT_API_KEY,
        management_api_host=f"localhost:{test_management_server_port_with_shared_store}",
    )


# =============================================================================
# Convenience Aliases (for backward compatibility)
# =============================================================================


@pytest_asyncio.fixture(scope="session")
async def test_client(test_server_port):
    """Alias for async_client using the common 'test_client' naming pattern.

    This fixture provides backward compatibility with test files that use
    the 'test_client' naming convention.

    Args:
        test_server_port: The port fixture from the root conftest.

    Yields:
        AsyncClient: A configured async client instance.
    """
    yield AsyncClient(api_key=server.API_KEY, api_host=f"localhost:{test_server_port}")


@pytest_asyncio.fixture(scope="session")
async def client(test_server_port):
    """Alias for async_client using the common 'client' naming pattern.

    This fixture provides backward compatibility with test files that use
    the 'client' naming convention.

    Args:
        test_server_port: The port fixture from the root conftest.

    Yields:
        AsyncClient: A configured async client instance.
    """
    yield AsyncClient(api_key=server.API_KEY, api_host=f"localhost:{test_server_port}")
