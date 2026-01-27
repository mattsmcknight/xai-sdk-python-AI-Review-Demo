"""Collections API types and client for the xAI SDK.

Design Note - Dataclass vs TypedDict Choice:
    This module uses TypedDict for configuration types (FieldDefinition,
    ChunkConfiguration, etc.). The choice between dataclass and TypedDict
    in this SDK follows these guidelines:

    Use TypedDict when:
    - Values are typically created as inline dict literals
    - The type is passed directly to APIs expecting dict-like objects
    - Maximum compatibility with existing dict-based code is needed
    - The type represents "data transfer" rather than "configuration"

    Use dataclass when:
    - The type is constructed via a constructor with keyword arguments
    - Default values are needed (dataclass provides clean syntax)
    - The type has methods (conversion, validation, etc.)
    - The type represents a "configuration object" the user instantiates

    TypedDict is chosen here because:
    1. Field definitions are naturally expressed as inline dicts:
       {"key": "title", "required": True, "inject_into_chunk": False, ...}
    2. The protobuf conversion functions expect dict-compatible inputs
    3. Pydantic TypeAdapter validates TypedDicts at runtime, combining
       static type checking with runtime validation

    See also: search.py for dataclass examples (SearchParameters)
"""
from __future__ import annotations

import datetime
from typing import Literal, Optional

import grpc
from pydantic import TypeAdapter
from typing_extensions import NotRequired, TypedDict

from .proto import (
    collections_pb2,
    collections_pb2_grpc,
    documents_pb2_grpc,
    files_pb2_grpc,
    shared_pb2,
    types_pb2,
)

__all__ = [
    "BaseClient",
    "Order",
    "CollectionSortBy",
    "DocumentSortBy",
    "HNSWMetric",
    "DocumentRetrievalMode",
    "FieldDefinition",
    "ChunkConfiguration",
    "CharsConfiguration",
    "TokensConfiguration",
    "DEFAULT_INDEXING_POLL_INTERVAL",
    "DEFAULT_INDEXING_TIMEOUT",
]

Order = Literal["asc", "desc"]

CollectionSortBy = Literal["name", "age"]
DocumentSortBy = Literal["name", "age", "size"]
HNSWMetric = Literal["cosine", "euclidean", "inner_product"]
DocumentRetrievalMode = Literal["hybrid", "semantic", "keyword"]

DEFAULT_INDEXING_POLL_INTERVAL = datetime.timedelta(seconds=10)
DEFAULT_INDEXING_TIMEOUT = datetime.timedelta(minutes=2)


class FieldDefinition(TypedDict):
    """Definition of a field that can be attached to documents in a collection.

    Design Note - Why TypedDict:
        This uses TypedDict rather than dataclass because field definitions are
        typically created inline as dict literals (e.g., {"key": "title", ...})
        and passed directly to API methods. TypedDict provides type checking
        for these dict literals while maintaining dict compatibility.

    Design Note - Why total=True (all keys required by default):
        TypedDict defaults to total=True, meaning all keys must be present unless
        explicitly marked with NotRequired. This is intentional for FieldDefinition
        because:

        1. Explicit Configuration: Field definitions control critical behaviors like
           uniqueness constraints and chunk injection. Forcing explicit values prevents
           accidental reliance on server defaults that may change.

        2. Fail-Fast Validation: Missing required fields are caught at type-check time
           (via mypy/pyright) and at runtime (via Pydantic validation), rather than
           producing subtle bugs when the API interprets missing values differently
           than expected.

        3. API Contract Clarity: The protobuf schema requires these fields. Making them
           required in the TypedDict mirrors the actual API contract, reducing surprise.

        Only 'description' uses NotRequired since it is genuinely optional metadata
        that has no behavioral impact when omitted.

    Field definitions specify constraints and behaviors for document metadata:

    - key: The name of the field (e.g., "title", "author", "isbn")
    - required: If True, documents missing this field will be rejected at upload time
    - inject_into_chunk: If True, the field's value is prepended to each chunk for
      contextual retrieval, improving search accuracy
    - unique: If True, the field's value must be unique across all documents in the
      collection; duplicates will be rejected
    - description: Optional explanation of what this field represents
    """

    key: str
    required: bool
    inject_into_chunk: bool
    unique: bool
    description: NotRequired[str]


class ChunkConfiguration(TypedDict, total=False):
    """Configuration for chunking documents.

    Design Note - Why TypedDict with total=False:
        ChunkConfiguration uses total=False because all fields are optional,
        allowing users to specify only the settings they want to customize.
        This differs from FieldDefinition which uses total=True to enforce
        explicit configuration of behavioral flags.

    Note: You must specify either `chars_configuration` or `tokens_configuration`, but not both.
    """

    chars_configuration: "CharsConfiguration"
    tokens_configuration: "TokensConfiguration"
    strip_whitespace: bool
    inject_name_into_chunks: bool


class CharsConfiguration(TypedDict):
    """Configuration for character-based chunking.

    Design Note - Why TypedDict:
        Like other configuration types in this module, CharsConfiguration uses
        TypedDict for inline dict literal construction and Pydantic validation.
    """

    max_chunk_size_chars: int
    chunk_overlap_chars: int


class TokensConfiguration(TypedDict):
    """Configuration for token-based chunking.

    Design Note - Why TypedDict:
        Like other configuration types in this module, TokensConfiguration uses
        TypedDict for inline dict literal construction and Pydantic validation.
    """

    max_chunk_size_tokens: int
    chunk_overlap_tokens: int
    encoding_name: str


# Create TypeAdapter instances for validation
FieldDefinitionValidator = TypeAdapter(FieldDefinition)
CharsConfigurationValidator = TypeAdapter(CharsConfiguration)
TokensConfigurationValidator = TypeAdapter(TokensConfiguration)
ChunkConfigurationValidator = TypeAdapter(ChunkConfiguration)


class BaseClient:
    """Base Client for interacting with the `Collections` API."""

    _documents_stub: documents_pb2_grpc.DocumentsStub
    _files_stub: files_pb2_grpc.FilesStub
    _management_api_channel: Optional[grpc.Channel | grpc.aio.Channel]

    def __init__(
        self,
        api_channel: grpc.Channel | grpc.aio.Channel,
        management_api_channel: Optional[grpc.Channel | grpc.aio.Channel],
    ):
        """Creates a new client based on a gRPC channel."""
        self._documents_stub = documents_pb2_grpc.DocumentsStub(api_channel)
        self._files_stub = files_pb2_grpc.FilesStub(api_channel)
        self._management_api_channel = management_api_channel

    @property
    def _collections_stub(self) -> collections_pb2_grpc.CollectionsStub:
        if self._management_api_channel is None:
            raise ValueError(
                "Management API key required for this operation. "
                "Collection management operations (create, update, delete, list) require a management API key. "
                "Either pass 'management_api_key' to the Client constructor or set the XAI_MANAGEMENT_KEY "
                "environment variable. You can obtain a management API key from the xAI console at https://console.x.ai"
            )
        if not hasattr(self, "_cached_collections_stub"):
            self._cached_collections_stub = collections_pb2_grpc.CollectionsStub(self._management_api_channel)
        return self._cached_collections_stub


def _order_to_pb(order: Order | None) -> shared_pb2.Ordering:
    match order:
        case "asc":
            return shared_pb2.Ordering.ORDERING_ASCENDING
        case "desc":
            return shared_pb2.Ordering.ORDERING_DESCENDING
        case _:
            return shared_pb2.Ordering.ORDERING_UNKNOWN


def _collection_sort_by_to_pb(sort_by: CollectionSortBy | None) -> collections_pb2.CollectionsSortBy:
    match sort_by:
        case "name":
            return collections_pb2.CollectionsSortBy.COLLECTIONS_SORT_BY_NAME
        case "age":
            return collections_pb2.CollectionsSortBy.COLLECTIONS_SORT_BY_AGE
        case _:
            return collections_pb2.CollectionsSortBy.COLLECTIONS_SORT_BY_NAME


def _document_sort_by_to_pb(sort_by: DocumentSortBy | None) -> collections_pb2.DocumentsSortBy:
    match sort_by:
        case "name":
            return collections_pb2.DocumentsSortBy.DOCUMENTS_SORT_BY_NAME
        case "age":
            return collections_pb2.DocumentsSortBy.DOCUMENTS_SORT_BY_AGE
        case "size":
            return collections_pb2.DocumentsSortBy.DOCUMENTS_SORT_BY_SIZE
        case _:
            return collections_pb2.DocumentsSortBy.DOCUMENTS_SORT_BY_NAME


def _field_definition_to_pb(field_definition: FieldDefinition) -> collections_pb2.FieldDefinition:
    validated = FieldDefinitionValidator.validate_python(field_definition)
    return collections_pb2.FieldDefinition(**validated)


def _hnsw_metric_to_pb(metric: HNSWMetric) -> types_pb2.HNSWMetric:
    match metric:
        case "cosine":
            return types_pb2.HNSWMetric.HNSW_METRIC_COSINE
        case "euclidean":
            return types_pb2.HNSWMetric.HNSW_METRIC_EUCLIDEAN
        case "inner_product":
            return types_pb2.HNSWMetric.HNSW_METRIC_INNER_PRODUCT
        case _:
            return types_pb2.HNSWMetric.HNSW_METRIC_UNKNOWN


def _validate_chunk_configuration(chunk_config: ChunkConfiguration) -> None:
    """Validate that only one of chars_configuration or tokens_configuration is set.

    Args:
        chunk_config: The chunk configuration dict to validate.

    Raises:
        ValueError: If both chars_configuration and tokens_configuration are specified.
    """
    has_chars = chunk_config.get("chars_configuration")
    has_tokens = chunk_config.get("tokens_configuration")

    if has_chars and has_tokens:
        raise ValueError(
            "Cannot specify both 'chars_configuration' and 'tokens_configuration'. "
            "Please specify only one chunking strategy."
        )


def _chars_configuration_to_pb(chars_config: CharsConfiguration) -> types_pb2.CharsConfiguration:
    """Convert CharsConfiguration to protobuf."""
    validated = CharsConfigurationValidator.validate_python(chars_config)
    return types_pb2.CharsConfiguration(**validated)


def _tokens_configuration_to_pb(tokens_config: TokensConfiguration) -> types_pb2.TokensConfiguration:
    """Convert TokensConfiguration to protobuf."""
    validated = TokensConfigurationValidator.validate_python(tokens_config)
    return types_pb2.TokensConfiguration(**validated)


def _chunk_configuration_to_pb(chunk_config: ChunkConfiguration) -> types_pb2.ChunkConfiguration:
    """Convert ChunkConfiguration to protobuf with validation.

    Args:
        chunk_config: A dict containing chunk configuration.

    Returns:
        A protobuf ChunkConfiguration.

    Raises:
        ValueError: If both chars_configuration and tokens_configuration are specified,
                   or if validation fails for any other reason.
        pydantic.ValidationError: If the provided dict doesn't match the expected schema.
    """
    validated = ChunkConfigurationValidator.validate_python(chunk_config)
    _validate_chunk_configuration(validated)
    return types_pb2.ChunkConfiguration(**validated)
