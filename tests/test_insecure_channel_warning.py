"""Tests for insecure channel security warning."""

import warnings

import pytest


class TestInsecureChannelWarning:
    """Tests for the security warning when using insecure channels."""

    def test_sync_client_warns_on_insecure_channel(self):
        """Sync client should emit a warning when using insecure channel."""
        from xai_sdk import Client

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            try:
                # This will fail to connect but should still emit the warning
                client = Client(
                    api_key="test-key",
                    api_host="localhost:50051",
                    use_insecure_channel=True,
                )
            except Exception:
                pass  # Expected - no server to connect to

            # Find UserWarnings about insecure channel
            insecure_warnings = [
                w for w in caught_warnings if issubclass(w.category, UserWarning) and "insecure" in str(w.message).lower()
            ]

            assert len(insecure_warnings) >= 1, "Expected at least one warning about insecure channel"
            warning_message = str(insecure_warnings[0].message)
            assert "plaintext" in warning_message.lower() or "insecure" in warning_message.lower()

    def test_sync_client_no_warning_on_secure_channel(self):
        """Sync client should NOT emit a warning when using secure channel."""
        from xai_sdk import Client

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            try:
                # This will fail to connect but should NOT emit the warning
                client = Client(
                    api_key="test-key",
                    api_host="localhost:50051",
                    use_insecure_channel=False,
                )
            except Exception:
                pass  # Expected - no server to connect to

            # Find UserWarnings about insecure channel
            insecure_warnings = [
                w for w in caught_warnings if issubclass(w.category, UserWarning) and "insecure" in str(w.message).lower()
            ]

            assert len(insecure_warnings) == 0, "Should not warn when using secure channel"

    def test_async_client_warns_on_insecure_channel(self):
        """Async client should emit a warning when using insecure channel."""
        from xai_sdk import AsyncClient

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            try:
                # This will fail to connect but should still emit the warning
                client = AsyncClient(
                    api_key="test-key",
                    api_host="localhost:50051",
                    use_insecure_channel=True,
                )
            except Exception:
                pass  # Expected - no server to connect to

            # Find UserWarnings about insecure channel
            insecure_warnings = [
                w for w in caught_warnings if issubclass(w.category, UserWarning) and "insecure" in str(w.message).lower()
            ]

            assert len(insecure_warnings) >= 1, "Expected at least one warning about insecure channel"

    def test_warning_mentions_local_development(self):
        """Warning message should mention this is for local development."""
        from xai_sdk import Client

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            try:
                client = Client(
                    api_key="test-key",
                    api_host="localhost:50051",
                    use_insecure_channel=True,
                )
            except Exception:
                pass

            insecure_warnings = [
                w for w in caught_warnings if issubclass(w.category, UserWarning) and "insecure" in str(w.message).lower()
            ]

            if insecure_warnings:
                warning_message = str(insecure_warnings[0].message).lower()
                assert "local" in warning_message or "development" in warning_message or "testing" in warning_message
