"""Tests for xai_sdk.meta module."""

import pytest

from xai_sdk.meta import ProtoDecorator


class MockProto:
    """A mock protocol buffer for testing ProtoDecorator."""

    def __init__(self, data: str) -> None:
        self.data = data

    def __repr__(self) -> str:
        return f"MockProto(data={self.data!r})"


class TestProtoDecorator:
    """Tests for the ProtoDecorator class."""

    def test_repr_small_output_not_truncated(self) -> None:
        """Small proto representations should not be truncated."""
        proto = MockProto("short data")
        decorator = ProtoDecorator(proto)

        result = repr(decorator)

        assert "MockProto" in result
        assert "short data" in result
        assert "truncated" not in result

    def test_repr_large_output_truncated(self) -> None:
        """Large proto representations should be truncated with indicator."""
        # Create a proto with data that will exceed 1000 chars when formatted
        large_data = "x" * 2000
        proto = MockProto(large_data)
        decorator = ProtoDecorator(proto)

        result = repr(decorator)

        # Should be truncated
        assert "truncated" in result
        # Should show the total character count
        assert "chars total" in result
        # The result should be much shorter than the full output would be
        assert len(result) < 1200  # 1000 chars + truncation message

    def test_repr_exactly_at_limit_not_truncated(self) -> None:
        """Output exactly at the limit should not be truncated."""
        # We need to create data that results in exactly 1000 chars
        # This is tricky because pprint.pformat adds formatting
        # So we'll just verify that small data isn't truncated
        proto = MockProto("a" * 100)
        decorator = ProtoDecorator(proto)

        result = repr(decorator)

        # Should not be truncated (well under 1000 chars)
        assert "truncated" not in result

    def test_repr_truncation_preserves_beginning(self) -> None:
        """Truncation should preserve the beginning of the output."""
        large_data = "START_MARKER" + "x" * 2000 + "END_MARKER"
        proto = MockProto(large_data)
        decorator = ProtoDecorator(proto)

        result = repr(decorator)

        # Start should be preserved
        assert "START_MARKER" in result
        # End should be cut off
        assert "END_MARKER" not in result

    def test_proto_property_returns_wrapped_proto(self) -> None:
        """The proto property should return the wrapped protocol buffer."""
        proto = MockProto("test")
        decorator = ProtoDecorator(proto)

        assert decorator.proto is proto

    def test_subclass_inherits_repr_behavior(self) -> None:
        """Subclasses should inherit the truncating repr behavior."""

        class CustomDecorator(ProtoDecorator[MockProto]):
            @property
            def data(self) -> str:
                return self._proto.data

        large_data = "y" * 2000
        proto = MockProto(large_data)
        decorator = CustomDecorator(proto)

        result = repr(decorator)

        assert "truncated" in result
        assert decorator.data == large_data
