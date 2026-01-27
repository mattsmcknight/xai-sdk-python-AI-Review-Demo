"""Model name type definitions.

Design Note on Model Types:
    ChatModel and ImageGenerationModel use Literal types for known model names
    to provide IDE autocomplete and type checking for common models.

    However, the SDK also accepts `str` for model names (via AllModels union)
    to support:
    - New models released before SDK updates
    - Custom/fine-tuned model names
    - Flexibility for advanced users

    This tradeoff prioritizes developer experience (autocomplete for common
    models) while maintaining forward compatibility (str fallback for new models).
"""
from __future__ import annotations

from typing import Literal, TypeAlias

__all__ = ["AllModels", "ChatModel", "ImageGenerationModel"]

ChatModel: TypeAlias = Literal[
    "grok-4",
    "grok-4-0709",
    "grok-4-latest",
    "grok-4-1-fast",
    "grok-4-1-fast-reasoning",
    "grok-4-1-fast-reasoning-latest",
    "grok-4-1-fast-non-reasoning",
    "grok-4-1-fast-non-reasoning-latest",
    "grok-4-fast",
    "grok-4-fast-reasoning",
    "grok-4-fast-reasoning-latest",
    "grok-4-fast-non-reasoning",
    "grok-4-fast-non-reasoning-latest",
    "grok-code-fast-1",
    "grok-3",
    "grok-3-latest",
    "grok-3-mini",
    "grok-3-fast",
    "grok-3-fast-latest",
    "grok-3-mini-fast",
    "grok-3-mini-fast-latest",
]

ImageGenerationModel: TypeAlias = Literal[
    "grok-2-image",
    "grok-2-image-1212",
    "grok-2-image-latest",
]

AllModels: TypeAlias = ChatModel | ImageGenerationModel | str
