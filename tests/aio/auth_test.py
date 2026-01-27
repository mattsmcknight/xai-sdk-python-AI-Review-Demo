"""Tests for async authentication API (API key info retrieval)."""

from unittest import mock

import pytest
import pytest_asyncio
from opentelemetry.trace import SpanKind

from xai_sdk import AsyncClient

from .. import server


@pytest.fixture(scope="session")
def test_server_port():
    """Session-scoped test server fixture for performance.

    Using session scope to share the test server across all tests in this module.
    """
    with server.run_test_server() as port:
        yield port


@pytest_asyncio.fixture(scope="session")
async def test_client(test_server_port: int):
    """Session-scoped async client fixture for auth tests.

    Using session scope to share the client across all tests in this module.
    This is safe because auth tests are read-only operations that don't modify
    server state. The client is properly closed when the session ends.
    """
    client = AsyncClient(api_key=server.API_KEY, api_host=f"localhost:{test_server_port}")
    yield client
    await client.close()


@pytest.mark.asyncio(loop_scope="session")
async def test_get_api_key_info(test_client: AsyncClient):
    api_key_info = await test_client.auth.get_api_key_info()
    assert api_key_info.redacted_api_key == "1**"
    assert api_key_info.name == "api key 0"


@mock.patch("xai_sdk.aio.auth.tracer")
@pytest.mark.asyncio(loop_scope="session")
async def test_get_api_key_info_creates_span_with_correct_attributes(
    mock_tracer: mock.MagicMock, test_client: AsyncClient
):
    await test_client.auth.get_api_key_info()

    mock_tracer.start_as_current_span.assert_called_once_with(
        name="get_api_key_info",
        kind=SpanKind.CLIENT,
    )
