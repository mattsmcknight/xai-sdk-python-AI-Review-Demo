"""Chat type aliases and mappings.

This module defines type aliases for chat-related parameters. Proto types
(e.g., chat_pb2.Content) are intentionally part of the public API to provide
full access to all protobuf fields. Use helper functions like text(), image(),
and file() from xai_sdk.chat for convenient construction without direct proto imports.
"""
from __future__ import annotations

from typing import Literal, TypeAlias

from ..proto import chat_pb2

__all__ = [
    "Content",
    "ImageDetail",
    "IncludeOption",
    "IncludeOptionMap",
    "ReasoningEffort",
    "ResponseFormat",
    "ToolMode",
]

ReasoningEffort: TypeAlias = Literal["low", "high"]
ImageDetail: TypeAlias = Literal["auto", "low", "high"]
Content: TypeAlias = str | chat_pb2.Content
ToolMode: TypeAlias = Literal["auto", "none", "required"]


# ResponseFormat Type Alias
# --------------------------
# NOTE: "json_schema" is intentionally NOT included in this type alias.
#
# For structured JSON output with schema validation, use the `parse()` method
# on ChatCompletionBuilder instead. The parse method provides:
#   - Automatic schema generation from Pydantic models
#   - Type-safe response parsing
#   - Better developer experience than raw json_schema
#
# Example:
#   response, data = client.chat.build(...).parse(MyModel)
#
# See: xai_sdk.sync.chat.ChatCompletionBuilder.parse()
#      xai_sdk.aio.chat.ChatCompletionBuilder.parse()
ResponseFormat: TypeAlias = Literal["text", "json_object"]

IncludeOption: TypeAlias = Literal[
    "web_search_call_output",
    "x_search_call_output",
    "code_execution_call_output",
    "collections_search_call_output",
    "attachment_search_call_output",
    "mcp_call_output",
    "inline_citations",
    "verbose_streaming",
]

IncludeOptionMap: dict[IncludeOption, "chat_pb2.IncludeOption"] = {
    "web_search_call_output": chat_pb2.IncludeOption.INCLUDE_OPTION_WEB_SEARCH_CALL_OUTPUT,
    "x_search_call_output": chat_pb2.IncludeOption.INCLUDE_OPTION_X_SEARCH_CALL_OUTPUT,
    "code_execution_call_output": chat_pb2.IncludeOption.INCLUDE_OPTION_CODE_EXECUTION_CALL_OUTPUT,
    "collections_search_call_output": chat_pb2.IncludeOption.INCLUDE_OPTION_COLLECTIONS_SEARCH_CALL_OUTPUT,
    "attachment_search_call_output": chat_pb2.IncludeOption.INCLUDE_OPTION_ATTACHMENT_SEARCH_CALL_OUTPUT,
    "mcp_call_output": chat_pb2.IncludeOption.INCLUDE_OPTION_MCP_CALL_OUTPUT,
    "inline_citations": chat_pb2.IncludeOption.INCLUDE_OPTION_INLINE_CITATIONS,
    "verbose_streaming": chat_pb2.IncludeOption.INCLUDE_OPTION_VERBOSE_STREAMING,
}
