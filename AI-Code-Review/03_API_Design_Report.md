# API Design Analysis Report

**Repository:** xAI Python SDK
**Analysis Date:** 2026-01-26
**Scope:** Interface consistency, parameter design, return types, naming conventions

---

## Overview

This report presents a comprehensive analysis of the xAI Python SDK's API design across four key dimensions: interface consistency between sync and async clients, parameter design patterns, return type conventions, and naming standards. The analysis evaluates adherence to Python best practices and identifies opportunities for improvement in developer experience.

---

## 1. Interface Consistency

This section examines the consistency of public interfaces between sync and async clients in the xAI Python SDK. Overall, the SDK demonstrates good consistency with a few notable exceptions that should be addressed.

### Findings

#### Finding 1.1: Inconsistent Span Attribute Name in File Upload Telemetry

- **Severity:** Low
- **Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/files.py:125` vs `/home/mattm/xai-sdk-python/src/xai_sdk/aio/files.py:126`
- **Issue:** The sync client uses `file.name` while the async client uses `file.filename` for the telemetry span attribute.

**Sync version:**
```python
span.set_attribute("file.name", res.filename)
```

**Async version:**
```python
span.set_attribute("file.filename", res.filename)
```

- **Recommendation:** Standardize on a single attribute name (`file.filename` aligns with the proto field name and is more descriptive). This affects observability dashboards and alerting rules that depend on consistent attribute names.

---

#### Finding 1.2: Inconsistent Span Attribute in File Delete Telemetry

- **Severity:** Low
- **Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/files.py:275` vs `/home/mattm/xai-sdk-python/src/xai_sdk/aio/files.py:274`
- **Issue:** The sync client sets `file.id` from `res.id` (response), while the async client sets `file.id` from the input `file_id` parameter.

**Sync version:**
```python
span.set_attribute("file.id", res.id)
```

**Async version:**
```python
span.set_attribute("file.id", file_id)
```

- **Recommendation:** Both should use `res.id` from the response for consistency and to ensure the logged ID matches what the server processed. The input `file_id` should equal `res.id`, but using the response value is more robust.

---

#### Finding 1.3: Internal Method Naming Inconsistency

- **Severity:** Low
- **Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/collections.py:361` vs `/home/mattm/xai-sdk-python/src/xai_sdk/aio/collections.py:358`
- **Issue:** The internal polling method has different names between sync and async clients.

**Sync version:**
```python
def _wait_for_indexing_to_complete(...)
```

**Async version:**
```python
async def _wait_for_indexing(...)
```

- **Recommendation:** While these are internal methods (prefixed with `_`), consistent naming aids maintainability. Standardize on `_wait_for_indexing` (shorter, clearer) or `_wait_for_indexing_to_complete` (more explicit) in both.

---

#### Finding 1.4: Return Type Inconsistency in add_existing_document

- **Severity:** Medium
- **Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/collections.py:400-427` vs `/home/mattm/xai-sdk-python/src/xai_sdk/aio/collections.py:397-424`
- **Issue:** The sync version has `return self._collections_stub...` (returns the proto response) while the async version has no return statement (returns `None`).

**Sync version:**
```python
def add_existing_document(...) -> None:
    ...
    return self._collections_stub.AddDocumentToCollection(...)  # Returns response
```

**Async version:**
```python
async def add_existing_document(...) -> None:
    ...
    await self._collections_stub.AddDocumentToCollection(...)  # No return
```

- **Recommendation:** Both methods are typed as returning `None`, but the sync version actually returns the proto response. Either:
  1. Update the type hint to return the response type and add return to async, or
  2. Remove the `return` from sync to match the type hint

Option 2 is preferred since the return type is already documented as `None`.

---

#### Finding 1.5: Consistent Method Signatures Across All Sub-Clients (Positive)

- **Severity:** Observation (Positive)
- **Location:** All sync/async client pairs

The SDK maintains excellent consistency in:
- Method names (`sample`, `stream`, `parse`, `defer`, etc.)
- Parameter names and ordering
- Return types (with minor exceptions noted above)
- Optional parameter defaults

**Example - Chat.defer signature is identical:**
```python
# Sync
def defer(self, *, timeout: Optional[datetime.timedelta] = None,
          interval: Optional[datetime.timedelta] = None) -> Response

# Async
async def defer(self, *, timeout: Optional[datetime.timedelta] = None,
                interval: Optional[datetime.timedelta] = None) -> Response
```

---

#### Finding 1.6: Appropriate Iterator Type Differences (Positive)

- **Severity:** Observation (Positive)
- **Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/chat.py:154` vs `/home/mattm/xai-sdk-python/src/xai_sdk/aio/chat.py:157`

Correctly uses `Iterator` for sync and `AsyncIterator` for async:

```python
# Sync
def stream(self) -> Iterator[tuple[Response, Chunk]]

# Async
async def stream(self) -> AsyncIterator[tuple[Response, Chunk]]
```

This is the correct pattern for Python async/sync parity.

---

#### Finding 1.7: Public API Surface is Well-Minimized (Positive)

- **Severity:** Observation (Positive)
- **Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/__init__.py`

The `__all__` export list is appropriately minimal:
```python
__all__ = ["AsyncClient", "Client", "__version__", "aio", "sync"]
```

This exposes only what users need while keeping internal implementation details private.

---

#### Finding 1.8: Consistent Parameter Ordering Convention (Positive)

- **Severity:** Observation (Positive)
- **Location:** All public methods

The SDK follows a consistent parameter ordering pattern:
1. Required positional parameters (resource IDs, names)
2. Optional positional parameters
3. Keyword-only parameters (after `*`) for optional configuration

**Example from collections.search:**
```python
def search(
    self,
    query: str,              # Required positional
    collection_ids: Sequence[str],  # Required positional
    limit: Optional[int] = None,    # Optional positional
    *,                              # Keyword-only marker
    instructions: Optional[str] = None,  # Optional keyword-only
    retrieval_mode: Optional[...] = None,  # Optional keyword-only
)
```

---

#### Finding 1.9: Deprecation Warnings Applied Consistently (Positive)

- **Severity:** Observation (Positive)
- **Location:** Chat sub-clients (sync and async)

Both sync and async clients apply identical deprecation warnings to batch methods:
```python
warnings.warn(
    "chat.sample_batch will be deprecated in a future version release. Use chat.sample() instead.",
    PendingDeprecationWarning,
    stacklevel=2,
)
```

This ensures users get consistent messaging regardless of which client they use.

---

#### Finding 1.10: API Versioning - No Explicit Version in API Calls

- **Severity:** Observation
- **Location:** All client files
- **Issue:** The SDK sends version metadata in headers but does not support explicit API versioning in method signatures.

```python
# From client.py:97-100
metadata = (metadata or ()) + (
    ("xai-sdk-version", f"python/{__version__}"),
    ("xai-sdk-language", f"python/{sys.version_info.major}.{sys.version_info.minor}"),
)
```

- **Recommendation:** This is acceptable for a gRPC-based SDK where the proto definitions handle versioning. The SDK version is properly communicated via metadata, which is the standard approach for gRPC services. No action needed unless the API introduces breaking changes that require explicit version selection.

---

### Section 1 Statistics

| Category | Count |
|----------|-------|
| Critical Issues | 0 |
| High Issues | 0 |
| Medium Issues | 1 |
| Low Issues | 3 |
| Positive Observations | 6 |

---

## 2. Parameter Design

This section analyzes parameter design patterns across the SDK, examining keyword-only argument enforcement, parameter ordering, default value handling, and type safety patterns.

### Findings

#### Finding 2.1: Excessive Parameter Count in chat.create() (High)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/chat.py:38-66`

**Issue:** The `create()` method accepts 24 parameters. This exceeds reasonable cognitive load limits (typically 5-7 parameters recommended). While many are optional, the sheer volume makes the API harder to learn and maintain.

**Recommendation:** Consider grouping related parameters into configuration objects:

```python
# Current (simplified):
def create(
    model, *, messages, max_tokens, temperature, top_p,
    frequency_penalty, presence_penalty, seed, stop,
    logprobs, top_logprobs, reasoning_effort,
    tools, tool_choice, parallel_tool_calls,
    response_format, search_parameters, store_messages,
    previous_response_id, use_encrypted_content, max_turns, include, ...
)

# Suggested grouping:
@dataclass
class SamplingConfig:
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    max_tokens: Optional[int] = None
    frequency_penalty: Optional[float] = None
    presence_penalty: Optional[float] = None
    seed: Optional[int] = None
    stop: Optional[Sequence[str]] = None

def create(
    model, *,
    messages: Optional[Sequence[Message]] = None,
    sampling: Optional[SamplingConfig] = None,
    tools: Optional[ToolsConfig] = None,
    storage: Optional[StorageConfig] = None,
    ...
)
```

**Impact:** Would improve discoverability and allow adding related parameters without signature churn.

---

#### Finding 2.2: Boolean Parameters Without Clear True/False Semantics (High)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/chat.py:50,54,60,62`

**Issue:** Multiple boolean parameters could lead to unclear call sites:

```python
logprobs: Optional[bool] = None
parallel_tool_calls: Optional[bool] = None
store_messages: Optional[bool] = None
use_encrypted_content: Optional[bool] = None
```

When called: `create(model, logprobs=True, parallel_tool_calls=False)` - the meaning of `True`/`False` requires documentation lookup.

**Recommendation:** For `parallel_tool_calls`, consider an enum:

```python
class ToolCallMode(Enum):
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
```

For the others, the boolean semantics are clearer (`store_messages=True` is reasonably intuitive).

**Severity Adjustment:** The booleans here are mostly well-named. Medium priority.

---

#### Finding 2.3: Inconsistent Keyword-Only Argument Enforcement (Medium)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/collections.py:36-43`

**Issue:** The `create()` method does not enforce keyword-only for optional parameters:

```python
def create(
    self,
    name: str,
    model_name: Optional[str] = None,  # Could be passed positionally
    chunk_configuration: Optional[...] = None,
    metric_space: Optional[...] = None,
    field_definitions: Optional[...] = None,
) -> ...:
```

Compare with `chat.create()` which correctly uses `*` after `model`:

```python
def create(
    self,
    model: Union[ChatModel, str],
    *,  # All following are keyword-only
    conversation_id: Optional[str] = None,
    ...
)
```

**Recommendation:** Add `*` after `name` parameter:

```python
def create(
    self,
    name: str,
    *,
    model_name: Optional[str] = None,
    ...
)
```

**Additional Occurrences:**
- `/home/mattm/xai-sdk-python/src/xai_sdk/sync/collections.py:106-113` - `list()` method
- `/home/mattm/xai-sdk-python/src/xai_sdk/sync/collections.py:429-436` - `list_documents()` method

---

#### Finding 2.4: Parameter Order Inconsistency in Related Methods (Medium)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/collections.py:471,506`

**Issue:** `get_document()` takes `(file_id, collection_id)` but `remove_document()` takes `(collection_id, file_id)`. This inconsistency creates cognitive load and potential for errors.

```python
def get_document(self, file_id: str, collection_id: str) -> ...:

def remove_document(self, collection_id: str, file_id: str) -> None:
```

**Recommendation:** Standardize parameter order across all document methods. Since `collection_id` is the container, it should logically come first.

---

#### Finding 2.5: Optional Parameter with Default Logic in Function Body (Medium)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/image.py:30,46`

**Issue:** `image_format` defaults to `None` but is immediately assigned `"url"`:

```python
def sample(
    self,
    prompt: str,
    model: str,
    *,
    user: Optional[str] = None,
    image_format: Optional[ImageFormat] = None,  # None default
) -> "ImageResponse":
    ...
    image_format = image_format or "url"  # Immediately defaulted
```

**Recommendation:** Use the actual default directly:

```python
image_format: ImageFormat = "url",
```

This makes the default visible in IDE autocomplete and documentation.

---

#### Finding 2.6: Missing Validation for Mutually Exclusive Parameters (Medium)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/chat.py:38-66`

**Issue:** Some parameters are implicitly mutually exclusive but have no validation:
- `previous_response_id` vs `messages` (server prepends history)
- `temperature` vs `top_p` (typically use one or the other)

**Recommendation:** Add validation or clear documentation:

```python
if previous_response_id and messages:
    warnings.warn(
        "When using previous_response_id, messages are appended to the stored history. "
        "Local chat.messages will not reflect the full conversation."
    )
```

---

#### Finding 2.7: Magic Numbers in Default Values (Low)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/sync/files.py:132`

**Issue:** `batch_size: int = 50` - the rationale for 50 is not documented.

**Recommendation:** Add a module constant with documentation:

```python
DEFAULT_BATCH_SIZE = 50  # Balances parallelism with connection pool limits
```

---

#### Finding 2.8: Inconsistent None Handling in Helper Converters (Low)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/files.py:69-77,80-90`

**Issue:** `_order_to_pb()` and `_sort_by_to_pb()` return default values when passed `None`, but this behavior is implicit:

```python
def _order_to_pb(order: Order | None) -> files_pb2.Ordering:
    match order:
        case "asc":
            return files_pb2.Ordering.ASCENDING
        case "desc":
            return files_pb2.Ordering.DESCENDING
        case _:  # Includes None
            return files_pb2.Ordering.ASCENDING
```

**Recommendation:** Make None handling explicit:

```python
def _order_to_pb(order: Order | None) -> files_pb2.Ordering:
    if order is None:
        return files_pb2.Ordering.ASCENDING  # Default
    match order:
        case "asc":
            return files_pb2.Ordering.ASCENDING
        case "desc":
            return files_pb2.Ordering.DESCENDING
        case _:
            raise ValueError(f"Invalid order: {order}")
```

---

#### Finding 2.9: TypedDict Without total=False Requires All Keys (Low)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/collections.py:28-46`

**Issue:** `FieldDefinition` TypedDict uses `NotRequired` for optional fields, which is correct. However, `CharsConfiguration` and `TokensConfiguration` require all fields:

```python
class CharsConfiguration(TypedDict):
    max_chunk_size_chars: int
    chunk_overlap_chars: int
```

This is fine for these simple cases, but inconsistent with `ChunkConfiguration(TypedDict, total=False)`.

**Recommendation:** Document the design choice or consider consistency.

---

#### Finding 2.10: Effective Use of Literal Types for Constrained Strings (Positive)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/files.py:12-13`, `/home/mattm/xai-sdk-python/src/xai_sdk/collections.py:17-23`

Good use of `Literal` types for constrained string values:

```python
Order = Literal["asc", "desc"]
SortBy = Literal["created_at", "filename", "size"]
HNSWMetric = Literal["cosine", "euclidean", "inner_product"]
```

This provides IDE autocomplete and type checking benefits.

---

#### Finding 2.11: Flexible Union Types for Proto/Python Interop (Positive)

**Location:** `/home/mattm/xai-sdk-python/src/xai_sdk/chat.py:53-64`

The SDK allows both Python-friendly types and raw protobufs:

```python
tool_choice: Optional[Union[ToolMode, chat_pb2.ToolChoice]] = None
response_format: Optional[Union[ResponseFormat, chat_pb2.ResponseFormat, type[BaseModel]]] = None
```

This is a good pattern for advanced users who need proto-level control.

---

#### Finding 2.12: Consistent Use of Optional[T] = None Pattern (Positive)

The codebase consistently uses `Optional[T] = None` rather than mixing with bare `T | None` or default sentinels. This consistency aids readability.

---

### Section 2 Statistics

| Severity | Count |
|----------|-------|
| Critical | 0     |
| High     | 2     |
| Medium   | 4     |
| Low      | 3     |
| Observation | 3  |

---

## 3. Return Types

This section analyzes return type patterns across the SDK, examining consistency in wrapper classes vs raw protobuf returns, optional handling, and iterator semantics.

### Files Analyzed
- `/home/mattm/xai-sdk-python/src/xai_sdk/chat.py`
- `/home/mattm/xai-sdk-python/src/xai_sdk/files.py`
- `/home/mattm/xai-sdk-python/src/xai_sdk/sync/chat.py`
- `/home/mattm/xai-sdk-python/src/xai_sdk/sync/files.py`
- `/home/mattm/xai-sdk-python/src/xai_sdk/aio/chat.py`
- `/home/mattm/xai-sdk-python/src/xai_sdk/aio/files.py`
- `/home/mattm/xai-sdk-python/src/xai_sdk/types/*.py`

### Findings

#### Finding 3.1: Inconsistent Return Types Between Raw Protobuf and Wrapper Classes (High)

**Severity:** High
**Location:** `sync/files.py:35`, `sync/files.py:218`, `sync/files.py:243`

**Issue:**
The Files API inconsistently returns raw protobuf objects (`files_pb2.File`, `files_pb2.ListFilesResponse`) while the Chat API consistently wraps protobufs in decorator classes (`Response`, `Chunk`). This creates an inconsistent developer experience.

```python
# files.py - Returns raw protobuf
def upload(...) -> files_pb2.File:

def list(...) -> files_pb2.ListFilesResponse:

def get(self, file_id: str) -> files_pb2.File:

# chat.py - Returns wrapped objects
def sample(self) -> Response:  # Response wraps chat_pb2.GetChatCompletionResponse
```

**Recommendation:**
Create wrapper classes for Files API responses to provide a consistent, Pythonic interface:

```python
class FileInfo(ProtoDecorator[files_pb2.File]):
    @property
    def id(self) -> str:
        return self._proto.id

    @property
    def filename(self) -> str:
        return self._proto.filename

def upload(...) -> FileInfo:
    ...
```

---

#### Finding 3.2: `_get_output` Returns Empty Proto Instead of Optional (High)

**Severity:** High
**Location:** `chat.py:1090-1103`

**Issue:**
The `_get_output` method returns an empty `CompletionOutput` proto when no matching output is found, rather than `None` or raising an exception. This masks potential errors and makes type narrowing impossible.

```python
def _get_output(self, *, sync: bool = False) -> chat_pb2.CompletionOutput:
    # ...
    if not outputs:
        return chat_pb2.CompletionOutput()  # Returns empty proto!
    return outputs[-1]
```

**Recommendation:**
Consider returning `Optional[chat_pb2.CompletionOutput]` or raising a descriptive exception when no output exists. At minimum, document this behavior explicitly:

```python
def _get_output(self, *, sync: bool = False) -> chat_pb2.CompletionOutput:
    """Returns the completion output for this response.

    Note: Returns an empty CompletionOutput if no matching outputs exist,
    which will have empty string values for content fields.
    """
```

---

#### Finding 3.3: Tuple Return Type for `parse()` Method (Medium)

**Severity:** Medium
**Location:** `sync/chat.py:258`, `aio/chat.py:265`

**Issue:**
The `parse()` method returns `tuple[Response, T]`, which is less self-documenting than a named structure. Callers must remember the tuple order.

```python
def parse(self, shape: type[T]) -> tuple[Response, T]:
    # Returns (response, parsed_model)
```

**Recommendation:**
Consider a `ParseResult` dataclass for clarity:

```python
@dataclass
class ParseResult(Generic[T]):
    response: Response
    parsed: T

def parse(self, shape: type[T]) -> ParseResult[T]:
```

Note: The current approach is acceptable for SDK simplicity; this is a trade-off decision.

---

#### Finding 3.4: Iterator Return Without Type Narrowing for Streaming (Medium)

**Severity:** Medium
**Location:** `sync/chat.py:154`, `aio/chat.py:157`

**Issue:**
The `stream()` method returns `Iterator[tuple[Response, Chunk]]` but the `Response` object is mutated during iteration. The final `Response` state is only valid after iteration completes, but this is not reflected in the type system.

```python
def stream(self) -> Iterator[tuple[Response, Chunk]]:
    response = Response(...)
    for chunk in stream:
        response.process_chunk(chunk)
        yield response, chunk_obj  # Response is partially complete
    # Only here is response fully populated
```

**Recommendation:**
Document this behavior clearly in the docstring. Consider whether the accumulated `Response` should be accessed differently:

```python
def stream(self) -> Iterator[tuple[Response, Chunk]]:
    """Streams chat completion response.

    Warning: The Response object is accumulated during iteration.
    Access response.content only after iteration completes for the
    full response, or use chunk.content for incremental access.
    """
```

---

#### Finding 3.5: `batch_upload` Returns Union Type Requiring isinstance Checks (Medium)

**Severity:** Medium
**Location:** `sync/files.py:134`, `aio/files.py:135`

**Issue:**
The `batch_upload` method returns `dict[int, Union[files_pb2.File, BaseException]]`, requiring callers to perform isinstance checks on every value.

```python
def batch_upload(...) -> dict[int, Union[files_pb2.File, BaseException]]:
```

**Recommendation:**
Consider a result wrapper that provides typed access:

```python
@dataclass
class BatchUploadResult:
    successful: dict[int, files_pb2.File]
    failed: dict[int, BaseException]

    def __getitem__(self, key: int) -> Union[files_pb2.File, BaseException]:
        return self.successful.get(key) or self.failed[key]
```

---

#### Finding 3.6: Missing Return Type on `_make_chat` Abstract Method (Medium)

**Severity:** Medium
**Location:** `chat.py:240`

**Issue:**
The `_make_chat` abstract method uses `**settings` with `Any` type inference for the return, relying on the generic `T` for typing which works but could be more explicit.

```python
@abc.abstractmethod
def _make_chat(self, conversation_id: Optional[str], batch_request_id: Optional[str], **settings) -> T:
    """Creates the proto wrapper for chat requests."""
```

**Recommendation:**
This is acceptable given the Generic[T] constraint, but consider adding TypedDict for settings to improve type safety on the keyword arguments.

---

#### Finding 3.7: `_invoke_progress` Has No Return Type Annotation (Low)

**Severity:** Low
**Location:** `files.py:41-66`

**Issue:**
The helper function `_invoke_progress` lacks a return type annotation.

```python
def _invoke_progress(
    progress: ProgressCallback, chunk_size: int, cumulative_bytes: int, total_bytes: int | None = None
) -> None:  # Missing annotation
```

**Recommendation:**
Add explicit `-> None` return type:

```python
def _invoke_progress(...) -> None:
```

---

#### Finding 3.8: Match Statements Without Exhaustive Handling (Low)

**Severity:** Low
**Location:** `files.py:69-90`

**Issue:**
The match statements have a catch-all `case _:` that returns a default instead of raising for invalid input. While this is defensive, it silently accepts invalid values.

```python
def _order_to_pb(order: Order | None) -> files_pb2.Ordering:
    match order:
        case "asc":
            return files_pb2.Ordering.ASCENDING
        case "desc":
            return files_pb2.Ordering.DESCENDING
        case _:
            return files_pb2.Ordering.ASCENDING  # Silent default
```

**Recommendation:**
Consider separating `None` handling from invalid value handling:

```python
def _order_to_pb(order: Order | None) -> files_pb2.Ordering:
    if order is None:
        return files_pb2.Ordering.ASCENDING
    match order:
        case "asc":
            return files_pb2.Ordering.ASCENDING
        case "desc":
            return files_pb2.Ordering.DESCENDING
    # Never reached due to Literal type, but satisfies exhaustiveness
```

---

#### Finding 3.9: Sequence vs List Return Type Semantics (Low)

**Severity:** Low
**Location:** `sync/chat.py:22`, `sync/chat.py:115`, `aio/chat.py:24`, `aio/chat.py:117`

**Issue:**
Methods consistently return `Sequence[Response]` rather than `list[Response]`. While `Sequence` is more abstract (good for input parameters), returning `list` would be more precise for outputs and allow list-specific operations.

```python
def get_stored_completion(self, response_id: str) -> Sequence[Response]:
    return [Response(response, i) for i in range(len(response.outputs))]  # Actually a list
```

**Recommendation:**
For return types, prefer `list[T]` over `Sequence[T]` when you are actually returning a list. This provides more precise type information to callers.

---

#### Finding 3.10: Consistent Use of TypeAlias for Domain Types (Positive)

**Location:** `types/chat.py`, `types/model.py`

The SDK makes excellent use of `TypeAlias` for domain-specific types like `ChatModel`, `ReasoningEffort`, and `ToolMode`. This provides good IntelliSense support and documentation.

```python
ReasoningEffort: TypeAlias = Literal["low", "high"]
ToolMode: TypeAlias = Literal["auto", "none", "required"]
```

---

#### Finding 3.11: Good Iterator vs AsyncIterator Parity (Positive)

**Location:** `sync/chat.py:154`, `aio/chat.py:157`

The SDK maintains good parity between sync and async versions:
- Sync: `Iterator[tuple[Response, Chunk]]`
- Async: `AsyncIterator[tuple[Response, Chunk]]`

This consistency helps users transition between sync and async code.

---

#### Finding 3.12: ProtoDecorator Pattern Well-Implemented (Positive)

**Location:** `meta.py`, `chat.py`

The `ProtoDecorator` generic class provides a clean abstraction over protobuf objects with proper type propagation through generics. The `Response` class extends this appropriately.

---

#### Finding 3.13: Comprehensive None Handling in Optional Parameters (Positive)

**Location:** Throughout `chat.py`

The SDK handles optional parameters well, using `Optional[T]` consistently and performing proper None checks before operations:

```python
include_pb: Optional[Sequence[chat_pb2.IncludeOption]] = None
if include is not None:
    include_pb = [...]
```

---

### Section 3 Statistics

| ID | Severity | Category | Location | Description |
|----|----------|----------|----------|-------------|
| 3.1 | High | Consistency | files.py | Raw protobuf vs wrapper class returns |
| 3.2 | High | Type Safety | chat.py:1090 | Empty proto returned instead of Optional |
| 3.3 | Medium | API Design | sync/chat.py:258 | Tuple return for parse() |
| 3.4 | Medium | Documentation | sync/chat.py:154 | Iterator mutation not reflected in types |
| 3.5 | Medium | API Design | sync/files.py:134 | Union return requiring isinstance |
| 3.6 | Medium | Type Safety | chat.py:240 | Generic settings kwargs |
| 3.7 | Low | Completeness | files.py:41 | Missing return type annotation |
| 3.8 | Low | Robustness | files.py:69 | Silent default in match |
| 3.9 | Low | Precision | sync/chat.py:22 | Sequence vs list return |

---

## 4. Naming Conventions

This section evaluates naming conventions across the SDK, examining method names, parameter clarity, class naming patterns, and adherence to Python community standards.

### Findings

#### Finding 4.1: CRUD Operation Pattern Inconsistency

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Medium** | `sync/files.py:243` | `get(file_id)` retrieves a file, but internally calls `RetrieveFile` RPC | Acceptable but document the mapping clearly |
| **Medium** | `sync/files.py:278` | `content(file_id)` returns file content - verb would be clearer | Consider `get_content()` or `download()` for clarity |
| **Low** | `sync/collections.py:471` | `get_document(file_id, collection_id)` - parameter order differs from other methods | Standardize to `(collection_id, file_id)` across all document methods |

**Pattern Analysis - CRUD Operations:**
```
Collections API:
  create()        - CREATE
  list()          - READ (multiple)
  get()           - READ (single)
  update()        - UPDATE
  delete()        - DELETE
  search()        - QUERY

Files API:
  upload()        - CREATE
  list()          - READ (multiple)
  get()           - READ (single)
  delete()        - DELETE
  content()       - READ (content)   <-- Inconsistent: should be get_content()

Batch API:
  create()        - CREATE
  list()          - READ (multiple)
  get()           - READ (single)
  cancel()        - ACTION
  add()           - ACTION
```

**Verdict:** The SDK correctly uses `get_` prefix for retrieval by ID and `list_` prefix for multi-item retrieval. The `content()` method is the only outlier.

---

#### Finding 4.2: Verb Prefix Consistency (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Low** | `sync/models.py:19-67` | Methods use `list_language_models()`, `get_language_model()` pattern | Consistent - Good |
| **Observation** | Multiple files | No use of `fetch_` or `retrieve_` prefixes in public API | Excellent consistency |

**Code Example - Consistent Pattern:**
```python
# sync/models.py - Exemplary naming
def list_language_models(self) -> Sequence[models_pb2.LanguageModel]: ...
def get_language_model(self, name: str) -> models_pb2.LanguageModel: ...
def list_embedding_models(self) -> Sequence[models_pb2.EmbeddingModel]: ...
def get_embedding_model(self, name: str) -> models_pb2.EmbeddingModel: ...
```

---

#### Finding 4.3: Ambiguous or Inconsistent Parameters

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Medium** | `chat.py:42-66` | `create()` has 24+ parameters - high cognitive load | Group related params into config objects |
| **Medium** | `collections.py:111` | `filter` parameter shadows builtin | Use `filter_expr` or `query_filter` |
| **Low** | `sync/files.py:33-34` | `filename` vs `file` - `file` is overloaded (path, bytes, or file-like) | Acceptable but clearly documented |
| **Low** | `sync/collections.py:471` | `get_document(file_id, collection_id)` - file_id first, but logically collection scopes document | Swap order: `(collection_id, file_id)` |
| **Observation** | `search.py:100-101` | `excluded_websites` vs `allowed_websites` - clear antonyms | Good naming |

**Code Example - Parameter Ordering Issue:**
```python
# sync/collections.py - Inconsistent parameter ordering
def get_document(self, file_id: str, collection_id: str) -> ...: ...
def remove_document(self, collection_id: str, file_id: str) -> ...: ...
def update_document(self, collection_id: str, file_id: str, ...) -> ...: ...
#                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
# get_document has opposite order from remove_document and update_document
```

---

#### Finding 4.4: Boolean Parameter Naming (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | `client.py:66` | `use_insecure_channel: bool = False` | Good - positive phrasing with clear default |
| **Observation** | `chat.py:60-62` | `store_messages`, `use_encrypted_content` | Good - action-oriented boolean names |
| **Low** | `search.py:103` | `safe_search: bool = True` | Good but could be `enable_safe_search` for clarity |

---

#### Finding 4.5: Client Hierarchy Naming (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | Multiple files | `BaseClient` -> `Client` pattern used consistently | Excellent |
| **Observation** | `sync/client.py`, `aio/client.py` | Sync `Client` vs `AsyncClient` naming | Good - follows Python conventions |

**Class Naming Pattern:**
```
xai_sdk/
  client.py          -> BaseClient (abstract)
  sync/client.py     -> Client (concrete sync)
  aio/client.py      -> Client (aliased as AsyncClient in __init__)

  chat.py            -> BaseClient, BaseChat
  sync/chat.py       -> Client, Chat
  aio/chat.py        -> Client, Chat
```

---

#### Finding 4.6: Response and Data Classes (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | `chat.py:1071` | `Response` class | Good - clear and simple |
| **Observation** | `chat.py:856` | `Chunk` for streaming chunks | Good |
| **Low** | `chat.py:992` | `_ResponseProtoDecorator` - internal but verbose | Acceptable for internal class |
| **Observation** | `batch.py:21,45` | `ListBatchResultsResponse`, `BatchResult` | Good - describes content |

---

#### Finding 4.7: Module Naming Mismatch

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | Package structure | `sync/`, `aio/` subpackages | Good - clear separation |
| **Observation** | `types/` | Type definitions separated | Good organization |
| **Medium** | `sync/tokenizer.py` | Module named `tokenizer.py` but client attribute is `tokenize` | Align: either `tokenize.py` or `client.tokenizer` |
| **Observation** | `poll_timer.py` | Utility module clearly named | Good |

**Code Example - Naming Mismatch:**
```python
# sync/client.py:24
tokenize: "tokenizer.Client"  # Attribute uses verb form

# But the module is:
# sync/tokenizer.py          # Module uses noun form
```

---

#### Finding 4.8: Module-Level Constants (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | `client.py:13,30,43` | `_DEFAULT_SERVICE_CONFIG_JSON`, `_MIB`, `_DEFAULT_RPC_TIMEOUT_SECONDS` | Good - SCREAMING_SNAKE_CASE with underscore prefix |
| **Observation** | `files.py:10` | `_CHUNK_SIZE = 3 << 20` | Good |
| **Observation** | `collections.py:24-25` | `DEFAULT_INDEXING_POLL_INTERVAL`, `DEFAULT_INDEXING_TIMEOUT` | Good - public defaults clearly named |

---

#### Finding 4.9: Type Aliases and Literals (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | `files.py:12-13` | `Order = Literal["asc", "desc"]`, `SortBy = Literal[...]` | Good - PascalCase for type aliases |
| **Observation** | `types/chat.py:15-22` | `ReasoningEffort`, `ImageDetail`, `ToolMode` | Good - clear, descriptive |
| **Observation** | `collections.py:17-22` | `CollectionSortBy`, `DocumentSortBy`, `HNSWMetric` | Good - domain-specific naming |

---

#### Finding 4.10: Private vs Public Naming (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | `chat.py:359` | `_make_request()` - internal method | Good |
| **Observation** | `chat.py:804` | `_process_content()` - internal helper | Good |
| **Observation** | `meta.py:46` | `_proto: T` - internal attribute | Good |
| **Low** | `image.py:71,95` | `_make_span_request_attributes()` is module-level but not re-exported | Consider moving to telemetry utils |

---

#### Finding 4.11: Attribute Visibility

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | `chat.py:32,247` | `_stub: chat_pb2_grpc.ChatStub` - internal | Good - implementation detail hidden |
| **Observation** | `client.py:153` | `_APIAuthPlugin` - internal class | Good - double underscore would be excessive |
| **Low** | `chat.py:333` | `response._index` accessed in `append()` | Accessing private attr - consider property |

**Code Example - Private Attribute Access:**
```python
# chat.py:333 - Accessing private attribute
if message._index is None:  # Accessing _index on Response object
    # ...
```

---

#### Finding 4.12: AI/ML Domain Terms (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | `chat.py:85,154` | `sample()`, `stream()` | Good - ML-appropriate terminology |
| **Observation** | `chat.py:258` | `parse()` - for structured output | Good - clear intent |
| **Observation** | `types/chat.py:15` | `ReasoningEffort` | Good - domain-specific |

---

#### Finding 4.13: Helper Function Naming (Positive)

| Severity | Location | Issue | Recommendation |
|----------|----------|-------|----------------|
| **Observation** | `chat.py:590-652` | `user()`, `assistant()`, `system()`, `developer()`, `tool_result()` | Excellent - intuitive message builders |
| **Observation** | `chat.py:655,747,757,762,788` | `tool()`, `required_tool()`, `text()`, `image()`, `file()` | Good - clear content builders |
| **Observation** | `search.py:98,154,195,241` | `web_source()`, `news_source()`, `x_source()`, `rss_source()` | Excellent - consistent factory pattern |

---

### Section 4 Statistics

| Severity | Count | Key Issues |
|----------|-------|------------|
| **Critical** | 0 | None |
| **High** | 0 | None |
| **Medium** | 4 | Parameter shadowing (`filter`), method naming (`content`), parameter ordering, module/attribute mismatch |
| **Low** | 7 | Minor inconsistencies in ordering, naming clarity |
| **Observation** | 25+ | Positive patterns documented |

---

### Positive Patterns to Preserve

- Consistent `get_`/`list_`/`create_`/`delete_`/`update_` CRUD prefixes
- Clear `BaseClient` -> `Client` inheritance hierarchy
- Excellent helper function naming (`user()`, `assistant()`, `web_source()`, etc.)
- Proper use of single underscore for private/internal members
- PascalCase for type aliases, SCREAMING_SNAKE_CASE for constants
- Domain-appropriate terminology (`sample()`, `stream()`, `parse()`)

---

### Naming Convention Quick Reference

```
CLASSES:
  BaseClient, Client, AsyncClient    - Abstract and concrete clients
  Response, Chunk, BatchResult       - Data containers
  PollTimer, ProtoDecorator          - Utilities

METHODS:
  create(), list(), get(), update(), delete()  - CRUD operations
  sample(), stream(), parse(), defer()         - AI operations
  upload(), download(), content()              - File operations

PARAMETERS:
  collection_id, file_id, batch_id   - Resource identifiers
  limit, order, sort_by              - Pagination/sorting
  timeout, interval                  - Time-related

CONSTANTS:
  _DEFAULT_*, _CHUNK_SIZE            - Private module constants
  DEFAULT_*                          - Public defaults

TYPE ALIASES:
  Order, SortBy, ImageFormat         - Literal unions
  ChatModel, ImageGenerationModel    - Model enums
```

---

## Summary

This section synthesizes findings from the four analysis areas conducted covering interface consistency, parameter design, return type patterns, and naming conventions.

### Overall Assessment

The xAI Python SDK demonstrates **solid API design fundamentals** with strong consistency between sync and async implementations, appropriate use of type annotations, and intuitive naming conventions that follow Python community standards. The SDK is well-structured for its primary use case as a gRPC-based client library.

**Overall Rating:** Good - Minor to moderate improvements recommended

Key strengths include excellent sync/async method signature parity, effective use of `Literal` types for constrained values, and intuitive helper functions for message building. Primary concerns center on excessive parameter counts in the chat API, inconsistent wrapper vs raw protobuf returns across sub-clients, and minor parameter ordering inconsistencies.

---

### Consolidated Findings by Severity

#### Critical (0)

*No critical findings identified.*

---

#### High (4)

| ID | Source | Finding | Location | Impact |
|----|--------|---------|----------|--------|
| H-1 | Section 2 | Excessive parameter count in `chat.create()` (24 parameters) | `chat.py:38-66` | High cognitive load, harder to learn and maintain |
| H-2 | Section 2 | Boolean parameters without clear true/false semantics | `chat.py:50,54,60,62` | Call sites require documentation lookup |
| H-3 | Section 3 | Inconsistent return types: raw protobuf vs wrapper classes | `sync/files.py:35,218,243` | Inconsistent developer experience across sub-clients |
| H-4 | Section 3 | `_get_output` returns empty proto instead of Optional | `chat.py:1090-1103` | Masks potential errors, impossible type narrowing |

---

#### Medium (9)

| ID | Source | Finding | Location | Impact |
|----|--------|---------|----------|--------|
| M-1 | Section 1 | Return type inconsistency in `add_existing_document` | `sync/collections.py:400-427` | Sync returns proto, async returns None despite typed as None |
| M-2 | Section 2 | Inconsistent keyword-only argument enforcement | `sync/collections.py:36-43` | Optional params can be passed positionally |
| M-3 | Section 2 | Parameter order inconsistency in document methods | `sync/collections.py:471,506` | `get_document(file_id, collection_id)` vs `remove_document(collection_id, file_id)` |
| M-4 | Section 2 | Optional parameter with default logic in function body | `sync/image.py:30,46` | Default value hidden from IDE/docs |
| M-5 | Section 2 | Missing validation for mutually exclusive parameters | `chat.py:38-66` | `previous_response_id` vs `messages` not validated |
| M-6 | Section 3 | Tuple return type for `parse()` method | `sync/chat.py:258` | Less self-documenting than named structure |
| M-7 | Section 3 | Iterator mutation not reflected in types for streaming | `sync/chat.py:154` | Response object state changes during iteration |
| M-8 | Section 3 | `batch_upload` returns Union requiring isinstance checks | `sync/files.py:134` | Awkward error handling for callers |
| M-9 | Section 4 | `filter` parameter shadows Python builtin | `collections.py:111` | Potential confusion, IDE warnings |

---

#### Low (16)

| ID | Source | Finding | Location |
|----|--------|---------|----------|
| L-1 | Section 1 | Inconsistent span attribute name in file upload telemetry | `sync/files.py:125` vs `aio/files.py:126` |
| L-2 | Section 1 | Inconsistent span attribute in file delete telemetry | `sync/files.py:275` vs `aio/files.py:274` |
| L-3 | Section 1 | Internal method naming inconsistency (`_wait_for_indexing` variants) | `sync/collections.py:361` vs `aio/collections.py:358` |
| L-4 | Section 2 | Magic numbers in default values (batch_size=50) | `sync/files.py:132` |
| L-5 | Section 2 | Inconsistent None handling in helper converters | `files.py:69-90` |
| L-6 | Section 2 | TypedDict without total=False in some configurations | `collections.py:28-46` |
| L-7 | Section 3 | `_invoke_progress` missing return type annotation | `files.py:41-66` |
| L-8 | Section 3 | Match statements without exhaustive handling | `files.py:69-90` |
| L-9 | Section 3 | `Sequence` return type when `list` would be more precise | `sync/chat.py:22` |
| L-10 | Section 4 | `content()` method inconsistent with CRUD pattern | `sync/files.py:278` |
| L-11 | Section 4 | Module named `tokenizer.py` but attribute is `tokenize` | `sync/tokenizer.py` |
| L-12 | Section 4 | Internal helper in module rather than utility | `image.py:71,95` |
| L-13 | Section 4 | Private attribute access across classes | `chat.py:333` |
| L-14 | Section 4 | `safe_search` could be `enable_safe_search` for clarity | `search.py:103` |
| L-15 | Section 3 | Missing return type on `_make_chat` abstract method kwargs | `chat.py:240` |
| L-16 | Section 4 | Proto re-export versioning strategy | `proto/__init__.py` |

---

### Common Patterns and Themes

#### Theme 1: Chat API Complexity

The chat API concentrates most HIGH severity issues. With 24 parameters on `create()`, multiple boolean flags, and mutually exclusive options without validation, this is the highest-friction area of the SDK. This reflects the inherent complexity of LLM chat APIs but could benefit from parameter grouping strategies.

**Affected Findings:** H-1, H-2, M-5

#### Theme 2: Sync/Async Consistency (Generally Excellent)

Despite being highlighted in Section 1, the SDK maintains strong method signature parity between sync and async clients. Issues are limited to telemetry attributes and one return type mismatch. This is an area of strength.

**Positive Observations:** Identical method signatures, appropriate `Iterator`/`AsyncIterator` usage, consistent deprecation warnings

**Minor Issues:** L-1, L-2, L-3, M-1

#### Theme 3: Wrapper vs Raw Protobuf Returns

The Chat API properly wraps protobuf responses in `Response` and `Chunk` classes, but the Files API returns raw `files_pb2.File` objects. This creates an inconsistent experience where some APIs feel Pythonic while others expose implementation details.

**Affected Findings:** H-3, M-6, M-8

#### Theme 4: Parameter Ordering and Keyword-Only Enforcement

Multiple methods allow optional parameters to be passed positionally, and document-related methods have inconsistent parameter ordering. These are small paper cuts that accumulate for users working across the API.

**Affected Findings:** M-2, M-3, L-11

#### Theme 5: Type System Usage (Generally Strong)

The SDK makes effective use of `Literal` types, `TypeAlias`, and `Optional[T]` patterns consistently. Minor improvements would include using `list` over `Sequence` for return types and explicit `None` handling in match statements.

**Positive Observations:** `Literal` types for constrained strings, `ProtoDecorator` generic pattern, comprehensive None handling

**Minor Issues:** L-5, L-7, L-8, L-9

---

### Prioritized Recommendations

#### Priority 1: High-Impact, Low-Effort (This Sprint)

| Action | Findings Addressed | Effort |
|--------|-------------------|--------|
| Fix parameter order in `get_document()` to `(collection_id, file_id)` | M-3, L-11 | Small |
| Add `*` for keyword-only enforcement in collections methods | M-2 | Small |
| Fix `add_existing_document` return consistency (remove `return` in sync) | M-1 | Small |
| Standardize telemetry attribute names (`file.filename`, use `res.id`) | L-1, L-2 | Small |
| Rename `filter` parameter to `filter_expr` or `query_filter` | M-9 | Small |

#### Priority 2: Medium-Impact, Medium-Effort (Next Sprint)

| Action | Findings Addressed | Effort |
|--------|-------------------|--------|
| Document `_get_output` empty proto behavior or return `Optional` | H-4 | Small-Medium |
| Add visible defaults for `image_format` parameter | M-4 | Small |
| Rename `content()` to `get_content()` for CRUD consistency | L-10 | Small |
| Document iterator mutation behavior in `stream()` docstring | M-7 | Small |
| Add `BatchUploadResult` wrapper for typed success/failure access | M-8 | Medium |

#### Priority 3: Design Improvements (2-3 Sprints)

| Action | Findings Addressed | Effort |
|--------|-------------------|--------|
| Create wrapper classes for Files API responses (`FileInfo`, etc.) | H-3 | Medium |
| Consider parameter grouping for `chat.create()` (`SamplingConfig`, etc.) | H-1 | Large |
| Evaluate `ParseResult` dataclass vs current tuple return | M-6 | Medium |
| Add validation/warning for mutually exclusive parameters | M-5 | Medium |

#### Priority 4: Polish (Backlog)

| Action | Findings Addressed | Effort |
|--------|-------------------|--------|
| Align internal method names (`_wait_for_indexing`) | L-3 | Small |
| Add constants for magic numbers with documentation | L-4 | Small |
| Explicit None handling in match statements | L-5, L-8 | Small |
| Add missing return type annotations | L-7 | Small |
| Consider `list` over `Sequence` for return types | L-9 | Small |

---

### Finding Count Summary

| Severity | Count |
|----------|-------|
| Critical | 0 |
| High | 4 |
| Medium | 9 |
| Low | 16 |
| **Total Issues** | **29** |
| Positive Observations | 30+ |

---

### Conclusion

The xAI Python SDK demonstrates mature API design with strong foundations in type safety, sync/async parity, and Python community conventions. The identified issues are primarily refinements rather than fundamental design problems.

**Key Strengths to Preserve:**
- Excellent sync/async method signature consistency
- Intuitive helper functions (`user()`, `assistant()`, `web_source()`)
- Effective use of `Literal` types and `TypeAlias`
- Clear `BaseClient` -> `Client` inheritance hierarchy
- Consistent CRUD operation naming (`get_`, `list_`, `create_`, etc.)

**Primary Areas for Improvement:**
- Chat API parameter complexity (consider grouping)
- Wrapper class consistency across sub-clients
- Parameter ordering standardization for document methods

The SDK is production-ready in its current state. The recommended improvements would elevate the developer experience but are not blocking for adoption.

---

## Appendix: File References

All file references from this analysis are located within the xAI Python SDK repository:

**Base Path:** `/home/mattm/xai-sdk-python/src/xai_sdk/`

| File | Lines Referenced |
|------|------------------|
| `chat.py` | 38-66, 50, 54, 60, 62, 85, 154, 240, 258, 333, 359, 590-652, 655, 747, 757, 762, 788, 804, 856, 992, 1071, 1090-1103 |
| `files.py` | 10, 12-13, 41-66, 69-90 |
| `collections.py` | 17-23, 24-25, 28-46, 111 |
| `client.py` | 13, 30, 43, 66, 97-100, 153 |
| `meta.py` | 46 |
| `image.py` | 71, 95 |
| `search.py` | 98-101, 103, 154, 195, 241 |
| `sync/chat.py` | 22, 115, 154, 258 |
| `sync/files.py` | 33-34, 35, 125, 132, 134, 218, 243, 275, 278 |
| `sync/collections.py` | 36-43, 106-113, 361, 400-427, 429-436, 471, 506 |
| `sync/image.py` | 30, 46 |
| `sync/models.py` | 19-67 |
| `sync/tokenizer.py` | (module naming) |
| `aio/chat.py` | 24, 117, 157, 265 |
| `aio/files.py` | 126, 135, 274 |
| `aio/collections.py` | 358, 397-424 |
| `types/chat.py` | 15-22 |
| `types/model.py` | (type aliases) |
| `proto/__init__.py` | (re-exports) |
