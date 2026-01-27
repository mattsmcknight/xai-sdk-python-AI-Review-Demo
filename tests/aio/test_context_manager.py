"""Tests for async context manager protocol on AsyncClient.

These tests verify that the `async with client:` pattern works correctly,
ensuring proper resource cleanup of gRPC channels.
"""

from unittest.mock import AsyncMock, patch

import pytest

from xai_sdk import AsyncClient

from .. import server


@pytest.fixture(scope="module")
def test_server_port():
    """Module-scoped test server fixture.

    Using module scope since these tests are focused on context manager
    behavior and don't need complete isolation between tests.
    """
    with server.run_test_server() as port:
        yield port


@pytest.fixture(scope="module")
def test_management_server_port():
    """Module-scoped management server fixture."""
    with server.run_test_management_server() as port:
        yield port


class TestAsyncContextManager:
    """Tests for AsyncClient async context manager protocol."""

    @pytest.mark.asyncio(loop_scope="session")
    async def test_context_manager_basic_usage(self, test_server_port):
        """Test that async with client: pattern works for basic operations."""
        async with AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
        ) as client:
            # Client should be usable within the context
            api_key_info = await client.auth.get_api_key_info()
            assert api_key_info.redacted_api_key == "1**"

    @pytest.mark.asyncio(loop_scope="session")
    async def test_context_manager_returns_client(self, test_server_port):
        """Test that __aenter__ returns the client instance."""
        client = AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
        )
        async with client as entered_client:
            # The entered client should be the same object
            assert entered_client is client

    @pytest.mark.asyncio(loop_scope="session")
    async def test_context_manager_calls_close_on_exit(self, test_server_port):
        """Test that close() is called when exiting the context."""
        client = AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
        )

        # Patch the close method to track if it was called
        with patch.object(client, "close", new_callable=AsyncMock) as mock_close:
            async with client:
                pass

            mock_close.assert_called_once()

    @pytest.mark.asyncio(loop_scope="session")
    async def test_context_manager_calls_close_on_exception(self, test_server_port):
        """Test that close() is called even when an exception occurs."""
        client = AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
        )

        with patch.object(client, "close", new_callable=AsyncMock) as mock_close:
            with pytest.raises(RuntimeError, match="Test exception"):
                async with client:
                    raise RuntimeError("Test exception")

            # close() should still be called despite the exception
            mock_close.assert_called_once()

    @pytest.mark.asyncio(loop_scope="session")
    async def test_context_manager_with_unified_client(
        self, test_server_port, test_management_server_port
    ):
        """Test context manager works with unified client (both API and management channels)."""
        async with AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
            management_api_key=server.MANAGEMENT_API_KEY,
            management_api_host=f"localhost:{test_management_server_port}",
        ) as client:
            # Both APIs should be usable
            api_key_info = await client.auth.get_api_key_info()
            assert api_key_info.redacted_api_key == "1**"

            collections = await client.collections.list()
            assert collections is not None

    @pytest.mark.asyncio(loop_scope="session")
    async def test_context_manager_closes_both_channels(
        self, test_server_port, test_management_server_port
    ):
        """Test that both API and management channels are closed."""
        client = AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
            management_api_key=server.MANAGEMENT_API_KEY,
            management_api_host=f"localhost:{test_management_server_port}",
        )

        # Get references to the channels before closing
        api_channel = client._api_channel
        management_channel = client._management_channel

        # Patch the close methods on the channels themselves
        with patch.object(api_channel, "close", new_callable=AsyncMock) as mock_api_close:
            with patch.object(management_channel, "close", new_callable=AsyncMock) as mock_mgmt_close:
                async with client:
                    pass

                # Both channels should be closed
                mock_api_close.assert_called_once()
                mock_mgmt_close.assert_called_once()

    @pytest.mark.asyncio(loop_scope="session")
    async def test_context_manager_does_not_propagate_exceptions(self, test_server_port):
        """Test that __aexit__ does not suppress exceptions."""
        with pytest.raises(ValueError, match="User error"):
            async with AsyncClient(
                api_key=server.API_KEY,
                api_host=f"localhost:{test_server_port}",
            ):
                raise ValueError("User error")

    @pytest.mark.asyncio(loop_scope="session")
    async def test_context_manager_with_insecure_channel(self, test_server_port):
        """Test context manager works with insecure channel option."""
        async with AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
            use_insecure_channel=True,
        ) as client:
            api_key_info = await client.auth.get_api_key_info()
            assert api_key_info.redacted_api_key == "1**"

    @pytest.mark.asyncio(loop_scope="session")
    async def test_explicit_close_and_context_manager(self, test_server_port):
        """Test that explicit close() followed by context exit works without error."""
        client = AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
        )

        async with client:
            # Explicitly close within the context (unusual but shouldn't crash)
            await client.close()

        # The context exit should handle the already-closed state gracefully
        # This tests that close() is idempotent when channels are None

    @pytest.mark.asyncio(loop_scope="session")
    async def test_multiple_operations_in_context(self, test_server_port):
        """Test that multiple operations work within a single context."""
        async with AsyncClient(
            api_key=server.API_KEY,
            api_host=f"localhost:{test_server_port}",
        ) as client:
            # Perform multiple operations
            result1 = await client.auth.get_api_key_info()
            assert result1.redacted_api_key == "1**"

            result2 = await client.auth.get_api_key_info()
            assert result2.redacted_api_key == "1**"

            # Operations should continue to work
            result3 = await client.auth.get_api_key_info()
            assert result3.redacted_api_key == "1**"
