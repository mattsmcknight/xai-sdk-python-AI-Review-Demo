# Test Fixture Scoping Strategy

This document describes the standardized fixture scoping patterns used across sync and async tests in this repository.

## Overview

Pytest fixture scoping determines how often a fixture is created and destroyed:
- `function` (default): Created for each test function
- `class`: Created once per test class
- `session`: Created once for the entire test session

## Scoping Decisions

### Session-Scoped Fixtures

The following fixtures use **session scope** for performance optimization:

| Fixture | Location | Rationale |
|---------|----------|-----------|
| `test_server_port` | `sync/client_test.py`, `aio/client_test.py` | gRPC server startup is expensive |
| `test_management_server_port` | `sync/client_test.py`, `aio/client_test.py` | Shared management server across client tests |
| `test_client` | `sync/auth_test.py`, `aio/auth_test.py` | Auth tests are read-only, safe to share |
| `test_server_port` | `aio/auth_test.py` | Supports the test_client fixture |
| `in_memory_store` | `sync/collections_test.py`, `aio/collections_test.py` | Shared data store across tests |
| `management_server` | `sync/collections_test.py`, `aio/collections_test.py` | Depends on in_memory_store |
| `client` | `sync/collections_test.py`, `aio/collections_test.py` | Connected to shared servers |

### Function-Scoped Fixtures

The following fixtures use **function scope** (default) for test isolation:

| Fixture | Location | Rationale |
|---------|----------|-----------|
| `mock_stub` | `sync/files_test.py` | Mock state should be isolated per test |
| `client_with_mock_stub` | `sync/files_test.py` | Uses mocked stub, no real server |

## Design Principles

### 1. Performance Over Isolation (When Safe)

gRPC server startup involves:
- Thread pool creation
- Port allocation
- TLS handshake setup

Session scope eliminates this overhead by starting servers once per test session.

### 2. Test Design for Shared State

Tests using session-scoped fixtures are designed to:
- Use `uuid.uuid4()` for unique resource names (no collisions)
- Use `>=` assertions instead of exact counts
- Preserve seed data that other tests depend on
- Avoid deleting shared resources

### 3. Sync/Async Consistency

Sync and async tests follow the same scoping patterns to:
- Ensure predictable behavior
- Simplify maintenance
- Enable straightforward code comparison

## Async-Specific Considerations

Async fixtures use `pytest_asyncio.fixture` decorator:

```python
@pytest_asyncio.fixture(scope="session")
async def test_client(test_server_port: int):
    client = AsyncClient(...)
    yield client
    await client.close()
```

Key differences from sync fixtures:
- Use `pytest_asyncio.fixture` instead of `pytest.fixture`
- Can use `await` for async cleanup in teardown
- Tests must use `@pytest.mark.asyncio(loop_scope="session")` to share the event loop

## Adding New Tests

When adding new tests:

1. **Prefer session scope** for server/client fixtures
2. **Use function scope** when tests require isolated state
3. **Document the rationale** in fixture docstrings
4. **Design tests to be additive** (create unique resources)

## Troubleshooting

### Tests fail with "server not running" errors
- Check that session-scoped server fixtures are properly yielding
- Ensure test ordering doesn't depend on specific execution order

### Tests fail with "resource already exists" errors
- Use `uuid.uuid4()` for unique resource names
- Check if a test is incorrectly expecting clean state

### Async tests fail with event loop errors
- Ensure `@pytest.mark.asyncio(loop_scope="session")` matches fixture scope
- Check that `pytest_asyncio.fixture` is used for async fixtures
