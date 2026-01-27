"""Test data factories for xAI SDK tests.

This module provides factory functions and classes for creating test data objects
commonly used in tests. These factories reduce boilerplate and ensure consistency
across test files.

Usage:
    from tests.factories import (
        MessageFactory,
        ResponseFactory,
        ChunkFactory,
        ToolFactory,
        CitationFactory,
        UsageFactory,
    )

    # Create a simple user message
    msg = MessageFactory.user("Hello, world!")

    # Create a response with default values
    response = ResponseFactory.create()

    # Create a response with custom content
    response = ResponseFactory.create(content="Custom response text")

    # Create a streaming chunk
    chunk = ChunkFactory.create(content="Hello, ")
"""

import json
import time
import uuid
from typing import Any, Optional, Sequence

from google.protobuf import timestamp_pb2

from xai_sdk.chat import Chunk, Response
from xai_sdk.proto import chat_pb2, sample_pb2, usage_pb2


class MessageFactory:
    """Factory for creating chat message protos."""

    @staticmethod
    def user(*content: str) -> chat_pb2.Message:
        """Create a user message.

        Args:
            *content: Text content parts for the message.

        Returns:
            A Message proto with ROLE_USER.
        """
        return chat_pb2.Message(
            role=chat_pb2.MessageRole.ROLE_USER,
            content=[chat_pb2.Content(text=c) for c in content],
        )

    @staticmethod
    def assistant(
        content: str = "",
        *,
        reasoning_content: str = "",
        encrypted_content: str = "",
        tool_calls: Optional[Sequence[chat_pb2.ToolCall]] = None,
    ) -> chat_pb2.Message:
        """Create an assistant message.

        Args:
            content: The main response content.
            reasoning_content: The reasoning trace content.
            encrypted_content: The encrypted content.
            tool_calls: Optional list of tool calls.

        Returns:
            A Message proto with ROLE_ASSISTANT.
        """
        msg = chat_pb2.Message(
            role=chat_pb2.MessageRole.ROLE_ASSISTANT,
            content=[chat_pb2.Content(text=content)],
            reasoning_content=reasoning_content,
            encrypted_content=encrypted_content,
        )
        if tool_calls:
            msg.tool_calls.extend(tool_calls)
        return msg

    @staticmethod
    def system(content: str) -> chat_pb2.Message:
        """Create a system message.

        Args:
            content: The system instruction content.

        Returns:
            A Message proto with ROLE_SYSTEM.
        """
        return chat_pb2.Message(
            role=chat_pb2.MessageRole.ROLE_SYSTEM,
            content=[chat_pb2.Content(text=content)],
        )

    @staticmethod
    def developer(content: str) -> chat_pb2.Message:
        """Create a developer message.

        Args:
            content: The developer instruction content.

        Returns:
            A Message proto with ROLE_DEVELOPER.
        """
        return chat_pb2.Message(
            role=chat_pb2.MessageRole.ROLE_DEVELOPER,
            content=[chat_pb2.Content(text=content)],
        )

    @staticmethod
    def tool_result(
        result: str,
        *,
        tool_call_id: Optional[str] = None,
    ) -> chat_pb2.Message:
        """Create a tool result message.

        Args:
            result: The tool execution result.
            tool_call_id: Optional ID linking to the tool call.

        Returns:
            A Message proto with ROLE_TOOL.
        """
        return chat_pb2.Message(
            role=chat_pb2.MessageRole.ROLE_TOOL,
            content=[chat_pb2.Content(text=result)],
            tool_call_id=tool_call_id or "",
        )


class ToolFactory:
    """Factory for creating tool-related protos."""

    @staticmethod
    def function(
        name: str = "test_function",
        description: str = "A test function",
        parameters: Optional[dict[str, Any]] = None,
    ) -> chat_pb2.Tool:
        """Create a function tool definition.

        Args:
            name: The function name.
            description: A description of what the function does.
            parameters: JSON schema for the function parameters.

        Returns:
            A Tool proto with a function definition.
        """
        if parameters is None:
            parameters = {
                "type": "object",
                "properties": {
                    "arg1": {"type": "string", "description": "First argument"},
                },
                "required": ["arg1"],
            }
        return chat_pb2.Tool(
            function=chat_pb2.Function(
                name=name,
                description=description,
                parameters=json.dumps(parameters),
            )
        )

    @staticmethod
    def tool_call(
        name: str = "test_function",
        arguments: Optional[dict[str, Any]] = None,
        *,
        tool_call_id: Optional[str] = None,
        tool_type: chat_pb2.ToolCallType = chat_pb2.ToolCallType.TOOL_CALL_TYPE_CLIENT_SIDE_TOOL,
    ) -> chat_pb2.ToolCall:
        """Create a tool call proto.

        Args:
            name: The function name being called.
            arguments: The arguments to pass to the function.
            tool_call_id: Unique identifier for the tool call.
            tool_type: The type of tool call.

        Returns:
            A ToolCall proto.
        """
        if arguments is None:
            arguments = {"arg1": "value1"}
        return chat_pb2.ToolCall(
            id=tool_call_id or f"call_{uuid.uuid4().hex[:8]}",
            type=tool_type,
            function=chat_pb2.FunctionCall(
                name=name,
                arguments=json.dumps(arguments),
            ),
        )

    @staticmethod
    def web_search_tool_call(
        query: str = "test query",
        *,
        tool_call_id: Optional[str] = None,
    ) -> chat_pb2.ToolCall:
        """Create a web search tool call.

        Args:
            query: The search query.
            tool_call_id: Unique identifier for the tool call.

        Returns:
            A ToolCall proto for web search.
        """
        return ToolFactory.tool_call(
            name="web_search",
            arguments={"query": query},
            tool_call_id=tool_call_id,
            tool_type=chat_pb2.ToolCallType.TOOL_CALL_TYPE_WEB_SEARCH_TOOL,
        )


class UsageFactory:
    """Factory for creating usage protos."""

    @staticmethod
    def create(
        prompt_tokens: int = 10,
        completion_tokens: int = 20,
        total_tokens: int = 30,
        *,
        reasoning_tokens: int = 0,
        cached_prompt_text_tokens: int = 0,
        prompt_text_tokens: int = 0,
        prompt_image_tokens: int = 0,
    ) -> usage_pb2.SamplingUsage:
        """Create a SamplingUsage proto.

        Args:
            prompt_tokens: Number of tokens in the prompt.
            completion_tokens: Number of tokens in the completion.
            total_tokens: Total number of tokens.
            reasoning_tokens: Number of reasoning tokens.
            cached_prompt_text_tokens: Number of cached prompt text tokens.
            prompt_text_tokens: Number of prompt text tokens.
            prompt_image_tokens: Number of prompt image tokens.

        Returns:
            A SamplingUsage proto.
        """
        return usage_pb2.SamplingUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            reasoning_tokens=reasoning_tokens,
            cached_prompt_text_tokens=cached_prompt_text_tokens,
            prompt_text_tokens=prompt_text_tokens,
            prompt_image_tokens=prompt_image_tokens,
        )


class CitationFactory:
    """Factory for creating citation protos."""

    @staticmethod
    def web_citation(
        url: str = "https://example.com/article",
        *,
        citation_id: str = "1",
        start_index: int = 0,
        end_index: int = 20,
    ) -> chat_pb2.InlineCitation:
        """Create a web citation.

        Args:
            url: The URL of the web source.
            citation_id: The display ID of the citation.
            start_index: Character position where citation starts.
            end_index: Character position where citation ends.

        Returns:
            An InlineCitation proto with a web citation.
        """
        return chat_pb2.InlineCitation(
            id=citation_id,
            start_index=start_index,
            end_index=end_index,
            web_citation=chat_pb2.WebCitation(url=url),
        )

    @staticmethod
    def x_citation(
        url: str = "https://x.com/user/status/123",
        *,
        citation_id: str = "1",
        start_index: int = 0,
        end_index: int = 20,
    ) -> chat_pb2.InlineCitation:
        """Create an X/Twitter citation.

        Args:
            url: The URL of the X post.
            citation_id: The display ID of the citation.
            start_index: Character position where citation starts.
            end_index: Character position where citation ends.

        Returns:
            An InlineCitation proto with an X citation.
        """
        return chat_pb2.InlineCitation(
            id=citation_id,
            start_index=start_index,
            end_index=end_index,
            x_citation=chat_pb2.XCitation(url=url),
        )


class DebugOutputFactory:
    """Factory for creating debug output protos."""

    @staticmethod
    def create(
        attempts: int = 1,
        request: str = "test request",
        prompt: str = "test prompt",
        responses: Optional[Sequence[str]] = None,
        chunks: Optional[Sequence[str]] = None,
        cache_read_count: int = 0,
        lb_address: str = "test.lb.address",
        sampler_tag: str = "test_sampler",
    ) -> chat_pb2.DebugOutput:
        """Create a DebugOutput proto.

        Args:
            attempts: Number of attempts made.
            request: The request string.
            prompt: The prompt string.
            responses: List of response strings.
            chunks: List of chunk strings.
            cache_read_count: Number of cache reads.
            lb_address: Load balancer address.
            sampler_tag: Sampler tag.

        Returns:
            A DebugOutput proto.
        """
        return chat_pb2.DebugOutput(
            attempts=attempts,
            request=request,
            prompt=prompt,
            responses=responses or [],
            chunks=chunks or [],
            cache_read_count=cache_read_count,
            lb_address=lb_address,
            sampler_tag=sampler_tag,
        )


class CompletionOutputFactory:
    """Factory for creating completion output protos."""

    @staticmethod
    def create(
        content: str = "Test response content",
        *,
        index: int = 0,
        role: chat_pb2.MessageRole = chat_pb2.MessageRole.ROLE_ASSISTANT,
        finish_reason: sample_pb2.FinishReason = sample_pb2.FinishReason.REASON_STOP,
        reasoning_content: str = "",
        encrypted_content: str = "",
        tool_calls: Optional[Sequence[chat_pb2.ToolCall]] = None,
        citations: Optional[Sequence[chat_pb2.InlineCitation]] = None,
    ) -> chat_pb2.CompletionOutput:
        """Create a CompletionOutput proto.

        Args:
            content: The main response content.
            index: Output index.
            role: The message role.
            finish_reason: The reason generation finished.
            reasoning_content: The reasoning trace content.
            encrypted_content: The encrypted content.
            tool_calls: Optional list of tool calls.
            citations: Optional list of inline citations.

        Returns:
            A CompletionOutput proto.
        """
        message = chat_pb2.CompletionMessage(
            role=role,
            content=content,
            reasoning_content=reasoning_content,
            encrypted_content=encrypted_content,
        )
        if tool_calls:
            message.tool_calls.extend(tool_calls)
        if citations:
            message.citations.extend(citations)

        return chat_pb2.CompletionOutput(
            index=index,
            message=message,
            finish_reason=finish_reason,
        )

    @staticmethod
    def tool_output(
        content: str = "Tool result",
        *,
        index: int = 1,
        tool_calls: Optional[Sequence[chat_pb2.ToolCall]] = None,
        encrypted_content: str = "",
    ) -> chat_pb2.CompletionOutput:
        """Create a tool output CompletionOutput proto.

        Args:
            content: The tool result content.
            index: Output index.
            tool_calls: Optional tool calls associated with the output.
            encrypted_content: Optional encrypted content.

        Returns:
            A CompletionOutput proto with ROLE_TOOL.
        """
        message = chat_pb2.CompletionMessage(
            role=chat_pb2.MessageRole.ROLE_TOOL,
            content=content,
            encrypted_content=encrypted_content,
        )
        if tool_calls:
            message.tool_calls.extend(tool_calls)

        return chat_pb2.CompletionOutput(
            index=index,
            message=message,
        )


class ResponseFactory:
    """Factory for creating Response objects and their underlying protos."""

    @staticmethod
    def create_proto(
        content: str = "Hello, this is a test response!",
        *,
        response_id: Optional[str] = None,
        model: str = "test-model",
        finish_reason: sample_pb2.FinishReason = sample_pb2.FinishReason.REASON_STOP,
        reasoning_content: str = "",
        encrypted_content: str = "",
        tool_calls: Optional[Sequence[chat_pb2.ToolCall]] = None,
        citations: Optional[Sequence[str]] = None,
        inline_citations: Optional[Sequence[chat_pb2.InlineCitation]] = None,
        usage: Optional[usage_pb2.SamplingUsage] = None,
        debug_output: Optional[chat_pb2.DebugOutput] = None,
        system_fingerprint: str = "test-fingerprint",
        outputs: Optional[Sequence[chat_pb2.CompletionOutput]] = None,
    ) -> chat_pb2.GetChatCompletionResponse:
        """Create a GetChatCompletionResponse proto.

        Args:
            content: The main response content.
            response_id: Unique response identifier.
            model: The model name.
            finish_reason: The reason generation finished.
            reasoning_content: The reasoning trace content.
            encrypted_content: The encrypted content.
            tool_calls: Optional list of tool calls.
            citations: Optional list of citation strings.
            inline_citations: Optional list of inline citation protos.
            usage: Optional usage proto (defaults to standard usage).
            debug_output: Optional debug output proto.
            system_fingerprint: System fingerprint string.
            outputs: Custom outputs (overrides content/finish_reason params if provided).

        Returns:
            A GetChatCompletionResponse proto.
        """
        if outputs is None:
            outputs = [
                CompletionOutputFactory.create(
                    content=content,
                    finish_reason=finish_reason,
                    reasoning_content=reasoning_content,
                    encrypted_content=encrypted_content,
                    tool_calls=tool_calls,
                    citations=inline_citations,
                )
            ]

        response = chat_pb2.GetChatCompletionResponse(
            id=response_id or f"resp_{uuid.uuid4().hex[:12]}",
            model=model,
            created=timestamp_pb2.Timestamp(seconds=int(time.time())),
            system_fingerprint=system_fingerprint,
            usage=usage or UsageFactory.create(),
            outputs=outputs,
        )

        if citations:
            response.citations.extend(citations)

        if debug_output:
            response.debug_output.CopyFrom(debug_output)

        return response

    @staticmethod
    def create(
        content: str = "Hello, this is a test response!",
        *,
        index: Optional[int] = 0,
        **kwargs: Any,
    ) -> Response:
        """Create a Response wrapper object.

        Args:
            content: The main response content.
            index: The output index to expose (0 for single, None for all).
            **kwargs: Additional arguments passed to create_proto.

        Returns:
            A Response object wrapping the proto.
        """
        proto = ResponseFactory.create_proto(content=content, **kwargs)
        return Response(proto, index)

    @staticmethod
    def with_tool_calls(
        tool_calls: Sequence[chat_pb2.ToolCall],
        *,
        content: str = "I'll help you with that.",
        index: Optional[int] = 0,
        finish_reason: sample_pb2.FinishReason = sample_pb2.FinishReason.REASON_TOOL_CALLS,
    ) -> Response:
        """Create a Response with tool calls.

        Args:
            tool_calls: The tool calls to include.
            content: The main response content.
            index: The output index to expose.
            finish_reason: The finish reason (defaults to REASON_TOOL_CALLS).

        Returns:
            A Response object with tool calls.
        """
        return ResponseFactory.create(
            content=content,
            tool_calls=tool_calls,
            finish_reason=finish_reason,
            index=index,
        )

    @staticmethod
    def with_reasoning(
        content: str = "Final answer",
        reasoning_content: str = "Step 1: Think about it\nStep 2: Figure it out",
        *,
        index: Optional[int] = 0,
    ) -> Response:
        """Create a Response with reasoning content.

        Args:
            content: The main response content.
            reasoning_content: The reasoning trace content.
            index: The output index to expose.

        Returns:
            A Response object with reasoning content.
        """
        return ResponseFactory.create(
            content=content,
            reasoning_content=reasoning_content,
            index=index,
        )

    @staticmethod
    def with_citations(
        content: str = "According to sources [[1]](url) the answer is yes.",
        citations: Optional[Sequence[str]] = None,
        inline_citations: Optional[Sequence[chat_pb2.InlineCitation]] = None,
        *,
        index: Optional[int] = 0,
    ) -> Response:
        """Create a Response with citations.

        Args:
            content: The main response content.
            citations: List of citation strings.
            inline_citations: List of InlineCitation protos.
            index: The output index to expose.

        Returns:
            A Response object with citations.
        """
        if citations is None:
            citations = ["https://example.com/source1", "https://example.com/source2"]
        if inline_citations is None:
            inline_citations = [
                CitationFactory.web_citation(
                    url="https://example.com/source1",
                    citation_id="1",
                    start_index=21,
                    end_index=34,
                ),
            ]
        return ResponseFactory.create(
            content=content,
            citations=citations,
            inline_citations=inline_citations,
            index=index,
        )

    @staticmethod
    def agentic_with_tool_outputs(
        assistant_content: str = "I found the information.",
        tool_output_content: str = "Tool execution result",
        tool_call: Optional[chat_pb2.ToolCall] = None,
    ) -> Response:
        """Create an agentic Response with multiple outputs including tool output.

        This creates a multi-output response typical of agentic tool calling,
        with an assistant message, a tool output, and a final assistant response.

        Args:
            assistant_content: The final assistant response content.
            tool_output_content: The tool output content.
            tool_call: The tool call (defaults to web search).

        Returns:
            A Response object with index=None for multi-output mode.
        """
        if tool_call is None:
            tool_call = ToolFactory.web_search_tool_call()

        outputs = [
            CompletionOutputFactory.create(
                content="",
                index=0,
                tool_calls=[tool_call],
            ),
            CompletionOutputFactory.tool_output(
                content=tool_output_content,
                index=1,
                tool_calls=[tool_call],
            ),
            CompletionOutputFactory.create(
                content=assistant_content,
                index=2,
            ),
        ]

        proto = ResponseFactory.create_proto(outputs=outputs)
        return Response(proto, None)  # None index for multi-output mode


class CompletionOutputChunkFactory:
    """Factory for creating completion output chunk protos."""

    @staticmethod
    def create(
        content: str = "",
        *,
        index: int = 0,
        role: chat_pb2.MessageRole = chat_pb2.MessageRole.ROLE_ASSISTANT,
        finish_reason: Optional[sample_pb2.FinishReason] = None,
        reasoning_content: str = "",
        encrypted_content: str = "",
        tool_calls: Optional[Sequence[chat_pb2.ToolCall]] = None,
        citations: Optional[Sequence[chat_pb2.InlineCitation]] = None,
    ) -> chat_pb2.CompletionOutputChunk:
        """Create a CompletionOutputChunk proto.

        Args:
            content: The content delta.
            index: Output index.
            role: The message role.
            finish_reason: The finish reason (None if not finished).
            reasoning_content: The reasoning content delta.
            encrypted_content: The encrypted content delta.
            tool_calls: Optional list of tool calls.
            citations: Optional list of inline citations.

        Returns:
            A CompletionOutputChunk proto.
        """
        delta = chat_pb2.Delta(
            role=role,
            content=content,
            reasoning_content=reasoning_content,
            encrypted_content=encrypted_content,
        )
        if tool_calls:
            delta.tool_calls.extend(tool_calls)
        if citations:
            delta.citations.extend(citations)

        chunk = chat_pb2.CompletionOutputChunk(
            index=index,
            delta=delta,
        )
        if finish_reason is not None:
            chunk.finish_reason = finish_reason

        return chunk


class ChunkFactory:
    """Factory for creating Chunk objects and their underlying protos."""

    @staticmethod
    def create_proto(
        content: str = "chunk ",
        *,
        chunk_id: Optional[str] = None,
        model: str = "test-model",
        index: int = 0,
        finish_reason: Optional[sample_pb2.FinishReason] = None,
        reasoning_content: str = "",
        tool_calls: Optional[Sequence[chat_pb2.ToolCall]] = None,
        citations: Optional[Sequence[str]] = None,
        inline_citations: Optional[Sequence[chat_pb2.InlineCitation]] = None,
        usage: Optional[usage_pb2.SamplingUsage] = None,
        debug_output: Optional[chat_pb2.DebugOutput] = None,
        system_fingerprint: str = "test-fingerprint",
        outputs: Optional[Sequence[chat_pb2.CompletionOutputChunk]] = None,
    ) -> chat_pb2.GetChatCompletionChunk:
        """Create a GetChatCompletionChunk proto.

        Args:
            content: The content delta.
            chunk_id: Unique chunk identifier.
            model: The model name.
            index: Output index.
            finish_reason: The finish reason (None if not finished).
            reasoning_content: The reasoning content delta.
            tool_calls: Optional list of tool calls.
            citations: Optional list of citation strings.
            inline_citations: Optional list of inline citation protos.
            usage: Optional usage proto.
            debug_output: Optional debug output proto.
            system_fingerprint: System fingerprint string.
            outputs: Custom outputs (overrides content/index params if provided).

        Returns:
            A GetChatCompletionChunk proto.
        """
        if outputs is None:
            outputs = [
                CompletionOutputChunkFactory.create(
                    content=content,
                    index=index,
                    finish_reason=finish_reason,
                    reasoning_content=reasoning_content,
                    tool_calls=tool_calls,
                    citations=inline_citations,
                )
            ]

        chunk = chat_pb2.GetChatCompletionChunk(
            id=chunk_id or f"chunk_{uuid.uuid4().hex[:12]}",
            model=model,
            created=timestamp_pb2.Timestamp(seconds=int(time.time())),
            system_fingerprint=system_fingerprint,
            outputs=outputs,
        )

        if usage:
            chunk.usage.CopyFrom(usage)

        if citations:
            chunk.citations.extend(citations)

        if debug_output:
            chunk.debug_output.CopyFrom(debug_output)

        return chunk

    @staticmethod
    def create(
        content: str = "chunk ",
        *,
        index: Optional[int] = 0,
        **kwargs: Any,
    ) -> Chunk:
        """Create a Chunk wrapper object.

        Args:
            content: The content delta.
            index: The output index to track (0 for single, None for all).
            **kwargs: Additional arguments passed to create_proto.

        Returns:
            A Chunk object wrapping the proto.
        """
        # Pass the index for creating the proto's output chunks
        proto = ChunkFactory.create_proto(content=content, index=index or 0, **kwargs)
        return Chunk(proto, index)

    @staticmethod
    def final(
        content: str = "",
        *,
        index: int = 0,
        finish_reason: sample_pb2.FinishReason = sample_pb2.FinishReason.REASON_STOP,
    ) -> Chunk:
        """Create a final chunk indicating stream completion.

        Args:
            content: Optional final content.
            index: Output index.
            finish_reason: The reason generation finished.

        Returns:
            A Chunk object with a finish reason set.
        """
        return ChunkFactory.create(
            content=content,
            index=index,
            finish_reason=finish_reason,
        )

    @staticmethod
    def with_tool_calls(
        tool_calls: Sequence[chat_pb2.ToolCall],
        *,
        content: str = "",
        index: int = 0,
        finish_reason: sample_pb2.FinishReason = sample_pb2.FinishReason.REASON_TOOL_CALLS,
    ) -> Chunk:
        """Create a chunk with tool calls.

        Args:
            tool_calls: The tool calls to include.
            content: Optional content.
            index: Output index.
            finish_reason: The finish reason.

        Returns:
            A Chunk object with tool calls.
        """
        return ChunkFactory.create(
            content=content,
            index=index,
            tool_calls=tool_calls,
            finish_reason=finish_reason,
        )

    @staticmethod
    def sequence(
        *parts: str,
        final_finish_reason: sample_pb2.FinishReason = sample_pb2.FinishReason.REASON_STOP,
    ) -> list[Chunk]:
        """Create a sequence of chunks simulating streaming.

        Args:
            *parts: Content parts for each chunk.
            final_finish_reason: The finish reason for the final chunk.

        Returns:
            A list of Chunk objects.
        """
        chunks = []
        for i, part in enumerate(parts):
            is_last = i == len(parts) - 1
            chunks.append(
                ChunkFactory.create(
                    content=part,
                    finish_reason=final_finish_reason if is_last else None,
                )
            )
        return chunks


class RequestSettingsFactory:
    """Factory for creating request settings protos."""

    @staticmethod
    def create(
        temperature: float = 0.5,
        top_p: float = 0.9,
        max_tokens: Optional[int] = None,
        user: Optional[str] = None,
        store_messages: bool = False,
        use_encrypted_content: bool = False,
    ) -> chat_pb2.RequestSettings:
        """Create a RequestSettings proto.

        Args:
            temperature: Sampling temperature.
            top_p: Nucleus sampling probability.
            max_tokens: Maximum tokens to generate.
            user: Optional user identifier.
            store_messages: Whether to store messages.
            use_encrypted_content: Whether to use encrypted content.

        Returns:
            A RequestSettings proto.
        """
        settings = chat_pb2.RequestSettings(
            temperature=temperature,
            top_p=top_p,
            store_messages=store_messages,
            use_encrypted_content=use_encrypted_content,
        )
        if max_tokens is not None:
            settings.max_tokens = max_tokens
        if user is not None:
            settings.user = user
        return settings
