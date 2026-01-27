from __future__ import annotations

import base64
from typing import Any, Literal, Sequence

import grpc

from .meta import ProtoDecorator
from .proto import image_pb2, image_pb2_grpc
from .telemetry import should_disable_sensitive_attributes

ImageFormat = Literal["base64", "url"]


class BaseClient:
    """Base Client for interacting with the `Image` API."""

    _stub: image_pb2_grpc.ImageStub

    def __init__(self, channel: grpc.Channel | grpc.aio.Channel):
        """Creates a new client based on a gRPC channel."""
        self._stub = image_pb2_grpc.ImageStub(channel)


class BaseImageResponse(ProtoDecorator[image_pb2.ImageResponse]):
    """Wrapper for image generation API responses with convenient access methods.

    This class wraps the raw protocol buffer response from the image generation API
    and provides Pythonic properties for accessing image data. It handles both URL
    and base64 response formats, with clear error messages when accessing data in
    the wrong format.

    The class is typically not instantiated directly. Instead, use the `Client.image.sample()`
    or `Client.image.sample_batch()` methods which return properly initialized response objects.

    Attributes:
        proto: The underlying protocol buffer response (inherited from ProtoDecorator).
        prompt: The actual prompt used after system rewriting.

    Example:
        Generate an image and access it as a URL:

        ```python
        from xai_sdk import Client

        client = Client(api_key="your-api-key")

        # Generate image with URL format (default)
        response = client.image.sample(
            prompt="A sunset over mountains",
            model="grok-2-image"
        )

        # Access the rewritten prompt
        print(f"Used prompt: {response.prompt}")

        # Access the image URL
        image_url = response.url
        print(f"Image available at: {image_url}")
        ```

        Generate an image and access it as base64:

        ```python
        # Generate image with base64 format
        response = client.image.sample(
            prompt="A sunset over mountains",
            model="grok-2-image",
            image_format="base64"
        )

        # Access the base64-encoded image data
        base64_data = response.base64
        print(f"Base64 length: {len(base64_data)}")
        ```

        Handle format mismatches:

        ```python
        # If you request URL format but try to access base64, you get a clear error
        response = client.image.sample(prompt="test", model="grok-2-image", image_format="url")
        try:
            _ = response.base64  # Raises ValueError
        except ValueError as e:
            print(f"Error: {e}")
            # Use response.url instead, or regenerate with image_format="base64"
        ```

    Raises:
        ValueError: When accessing `.url` on a response generated with `image_format="base64"`,
            or when accessing `.base64` on a response generated with `image_format="url"`.
            The error message indicates which property to use instead.

    See Also:
        - `xai_sdk.sync.image.ImageResponse`: Synchronous client response with `.image` property.
        - `xai_sdk.aio.image.ImageResponse`: Async client response with async `.image` property.
    """

    _image: image_pb2.GeneratedImage

    def __init__(self, proto: image_pb2.ImageResponse, index: int) -> None:
        """Initializes a new instance of the `ImageResponse` class.

        Args:
            proto: The proto to wrap.
            index: The index of the image within that proto to expose (0-indexed).
                For single image responses, this is typically 0. For batch responses,
                each image in the batch gets its own response object with the
                corresponding index.

        Raises:
            IndexError: If the index is out of range for the images in the proto.
        """
        super().__init__(proto)
        self._image = proto.images[index]

    @property
    def prompt(self) -> str:
        """The actual prompt used to generate the image.

        This is different from the prompt used in the request because prompts get rewritten by the
        system to improve image quality and consistency.

        Returns:
            The rewritten/upsampled prompt string that was actually sent to the model.
        """
        return self._image.up_sampled_prompt

    @property
    def url(self) -> str:
        """Returns the URL where the generated image is hosted.

        Use this property when the image was generated with `image_format="url"` (the default).
        The URL points to a hosted version of the generated image that can be downloaded
        or embedded directly.

        Returns:
            The URL string where the image can be accessed.

        Raises:
            ValueError: If the image was generated with `image_format="base64"`.
                The error message indicates to use the `.base64` property instead.
        """
        url = self._image.url
        if not url:
            raise ValueError(
                "Image was not returned via URL. "
                "This image was generated with format='base64'. "
                "Use the .base64 property instead, or regenerate with format='url'."
            )
        return url

    @property
    def base64(self) -> str:
        """Returns the image as a base64-encoded string.

        Use this property when the image was generated with `image_format="base64"`.
        The string includes a data URI prefix (e.g., "data:image/jpeg;base64,...")
        followed by the base64-encoded image data.

        Returns:
            The base64-encoded image string with data URI prefix.

        Raises:
            ValueError: If the image was generated with `image_format="url"`.
                The error message indicates to use the `.url` property instead.
        """
        value = self._image.base64
        if not value:
            raise ValueError(
                "Image was not returned via base64. "
                "This image was generated with format='url'. "
                "Use the .url property instead, or regenerate with format='base64'."
            )
        return value

    def _decode_base64(self) -> bytes:
        """Decodes the base64 image data into raw bytes.

        This is an internal method used by subclasses to convert the base64-encoded
        image string into raw image bytes (typically JPEG format).

        Returns:
            The raw image data as bytes.

        Raises:
            ValueError: If the image was not generated with `image_format="base64"`.
                This is raised by the underlying `.base64` property access.
            ValueError: If the base64 string does not contain the expected
                "base64," delimiter for parsing the data URI.
        """
        encoded = self.base64
        # Remove the prefix.
        _, encoded_buffer = encoded.split("base64,", 1)
        return base64.b64decode(encoded_buffer)


def _make_span_request_attributes(request: image_pb2.GenerateImageRequest) -> dict[str, str | int]:
    """Creates the image sampling span request attributes."""
    attributes: dict[str, str | int] = {
        "gen_ai.operation.name": "generate_image",
        "gen_ai.request.model": request.model,
        "gen_ai.system": "xai",
    }

    if should_disable_sensitive_attributes():
        return attributes

    attributes["gen_ai.request.image.format"] = (
        image_pb2.ImageFormat.Name(request.format).removeprefix("IMG_FORMAT_").lower()
    )
    attributes["gen_ai.prompt"] = request.prompt

    if request.HasField("n"):
        attributes["gen_ai.request.image.count"] = request.n
    if request.user:
        attributes["user_id"] = request.user

    return attributes


def _make_span_response_attributes(
    request: image_pb2.GenerateImageRequest, responses: Sequence[BaseImageResponse]
) -> dict[str, Any]:
    """Creates the image sampling span response attributes."""
    attributes: dict[str, Any] = {
        "gen_ai.response.model": request.model,
    }

    if should_disable_sensitive_attributes():
        return attributes

    attributes["gen_ai.response.image.format"] = (
        image_pb2.ImageFormat.Name(request.format).removeprefix("IMG_FORMAT_").lower()
    )
    for index, response in enumerate(responses):
        attributes[f"gen_ai.response.{index}.image.up_sampled_prompt"] = response.prompt
        if request.format == image_pb2.ImageFormat.IMG_FORMAT_URL:
            attributes[f"gen_ai.response.{index}.image.url"] = response.url
        elif request.format == image_pb2.ImageFormat.IMG_FORMAT_BASE64:
            attributes[f"gen_ai.response.{index}.image.base64"] = response.base64

    return attributes


def convert_image_format_to_pb(image_format: ImageFormat) -> image_pb2.ImageFormat:
    """Converts a string literal representation of an image format to its protobuf enum variant."""
    match image_format:
        case "base64":
            return image_pb2.ImageFormat.IMG_FORMAT_BASE64
        case "url":
            return image_pb2.ImageFormat.IMG_FORMAT_URL
        case _:
            raise ValueError(f"Invalid image format {image_format}.")
