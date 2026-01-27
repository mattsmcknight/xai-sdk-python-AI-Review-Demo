"""Root-level shared pytest fixtures for xai-sdk tests.

This module provides common fixtures used across both sync and async test suites.
It centralizes test server setup and shared configuration to reduce duplication.

NAMING CONVENTION:
Fixtures in this file use a 'shared_' prefix to avoid name conflicts with
test-file-local fixtures. Test files that define their own fixtures with
names like 'test_server_port' will use their local versions.

USAGE:
- Tests that need the shared fixtures can request them by name
- Tests that need custom fixture configurations can define local fixtures
- Local fixtures (in test files) take precedence over conftest fixtures
"""

import pytest

from . import server


# =============================================================================
# Test Server Fixtures (shared across tests)
# =============================================================================


@pytest.fixture(scope="session")
def test_server_port():
    """Run the test gRPC server and yield its port.

    This fixture starts a test server that provides mock implementations
    of all xAI SDK services. The server runs for the duration of the
    test session and is shared across all tests that request it.

    Note: This fixture may be overridden by test-file-local fixtures
    if a test module defines its own 'test_server_port'.

    Yields:
        int: The port number the test server is listening on.
    """
    with server.run_test_server() as port:
        yield port


@pytest.fixture(scope="session")
def test_management_server_port():
    """Run the test management gRPC server and yield its port.

    This fixture starts a separate test server for management API endpoints
    (collections, documents, etc.). It runs for the duration of the test
    session.

    Note: This fixture may be overridden by test-file-local fixtures
    if a test module defines its own 'test_management_server_port'.

    Yields:
        int: The port number the management test server is listening on.
    """
    with server.run_test_management_server() as port:
        yield port


# =============================================================================
# Shared In-Memory Store Fixtures
# =============================================================================


@pytest.fixture(scope="session")
def shared_in_memory_store():
    """Create a shared in-memory store for tests requiring state coordination.

    This fixture creates an InMemoryStore that can be shared between the
    main test server and management server when they need to coordinate
    state (e.g., for files uploaded via one API being referenced in another).

    Yields:
        InMemoryStore: A shared store instance.
    """
    return server.InMemoryStore()


@pytest.fixture(scope="session")
def test_server_port_with_shared_store(shared_in_memory_store):
    """Run the test server with a shared in-memory store.

    Use this fixture when tests need to coordinate state between the
    main API and management API servers.

    Args:
        shared_in_memory_store: The shared store fixture.

    Yields:
        int: The port number the test server is listening on.
    """
    with server.run_test_server(in_memory_store=shared_in_memory_store) as port:
        yield port


@pytest.fixture(scope="session")
def test_management_server_port_with_shared_store(shared_in_memory_store):
    """Run the management test server with a shared in-memory store.

    Use this fixture when tests need to coordinate state between the
    main API and management API servers.

    Args:
        shared_in_memory_store: The shared store fixture.

    Yields:
        int: The port number the management test server is listening on.
    """
    with server.run_test_management_server(in_memory_store=shared_in_memory_store) as port:
        yield port


# =============================================================================
# Server Configuration Constants
# =============================================================================


@pytest.fixture(scope="session")
def api_key():
    """Return the test API key.

    Returns:
        str: The API key expected by the test server.
    """
    return server.API_KEY


@pytest.fixture(scope="session")
def management_api_key():
    """Return the test management API key.

    Returns:
        str: The management API key expected by the test management server.
    """
    return server.MANAGEMENT_API_KEY
