from __future__ import annotations

from typing import Optional, Sequence

import grpc

from .chat import Response
from .meta import ProtoDecorator
from .proto import batch_pb2, batch_pb2_grpc


class BaseClient:
    """Base client for interacting with the Batch API.

    The Batch API enables asynchronous processing of multiple chat completion requests
    in a single batch operation. This is useful for high-throughput workloads where
    immediate responses are not required, such as bulk data processing, offline
    analysis, or scheduled tasks.

    Batch processing workflow:
        1. Create a batch using `create()` with a descriptive name
        2. Add chat requests to the batch using `add()`
        3. Poll for completion using `get()` to check batch state
        4. Retrieve results using `list_batch_results()` once processing completes

    This base class is extended by synchronous (`sync.batch.Client`) and asynchronous
    (`aio.batch.Client`) implementations that provide the full set of batch operations.

    Attributes:
        _stub: The gRPC stub for communicating with the Batch management service.

    Example:
        ```python
        from xai_sdk import Client

        client = Client()

        # Create a batch and add requests
        batch = client.batch.create(batch_name="analysis_batch")
        client.batch.add(batch_id=batch.batch_id, batch_requests=chat_requests)

        # Poll for completion
        while client.batch.get(batch.batch_id).state.num_pending > 0:
            time.sleep(5)

        # Retrieve results
        results = client.batch.list_batch_results(batch_id=batch.batch_id)
        for result in results.succeeded:
            print(result.response.content)
        ```
    """

    # Stub to send grpc requests
    _stub: batch_pb2_grpc.BatchMgmtStub

    def __init__(self, channel: grpc.Channel | grpc.aio.Channel):
        """Create a new client based on a gRPC channel.

        Args:
            channel: A gRPC channel (synchronous or asynchronous) connected to
                the xAI API server.
        """
        self._stub = batch_pb2_grpc.BatchMgmtStub(channel)


class ListBatchResultsResponse(ProtoDecorator[batch_pb2.ListBatchResultsResponse]):
    """A page of batch results from `Client.batch.list_batch_results()`."""

    @property
    def results(self) -> Sequence["BatchResult"]:
        """All batch results regardless of success or failure."""
        return [BatchResult(result) for result in self.proto.results]

    @property
    def succeeded(self) -> Sequence["BatchResult"]:
        """Returns only the successful batch results."""
        return [BatchResult(result) for result in self.proto.results if result.error.code == 0]

    @property
    def failed(self) -> Sequence["BatchResult"]:
        """Returns only the failed batch results."""
        return [BatchResult(result) for result in self.proto.results if result.error.code != 0]

    @property
    def pagination_token(self) -> Optional[str]:
        """The pagination token to fetch the next page of results."""
        return self.proto.pagination_token if self.proto.pagination_token else None


class BatchResult(ProtoDecorator[batch_pb2.BatchResult]):
    """The processing result of a single batch request."""

    @property
    def batch_request_id(self) -> str:
        """The ID of the batch request.

        This is either supplied by user in `BatchRequest.batch_request_id`, or generated
        by Batch API service if not provided by user. It is unique within the batch.
        """
        return self.proto.batch_request_id

    @property
    def response(self) -> Response:
        """The completion response from processing this batch request.

        Returns:
            The `Response` object.
        """
        return Response(self.proto.response.completion_response, 0)

    @property
    def has_error(self) -> bool:
        """Returns True if this batch request failed."""
        return self.proto.error.code != 0

    @property
    def is_success(self) -> bool:
        """Returns True if this batch request succeeded."""
        return self.proto.error.code == 0

    @property
    def error_message(self) -> Optional[str]:
        """Returns the error message if the request failed, None otherwise."""
        if self.proto.error.code != 0:
            return self.proto.error.message
        return None
