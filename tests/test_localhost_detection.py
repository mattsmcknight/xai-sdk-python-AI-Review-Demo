"""Tests for localhost detection functionality."""

import pytest

from xai_sdk.client import is_localhost


class TestIsLocalhost:
    """Test cases for the is_localhost function."""

    @pytest.mark.parametrize(
        "host",
        [
            # localhost variations
            "localhost",
            "localhost:8080",
            "localhost:443",
            "LOCALHOST",
            "LOCALHOST:8080",
            "Localhost",
            "Localhost:9000",
            # IPv4 loopback
            "127.0.0.1",
            "127.0.0.1:8080",
            "127.0.0.1:443",
            # IPv6 loopback (bracketed format as used in host:port notation)
            "[::1]",
            "[::1]:8080",
            "[::1]:443",
        ],
    )
    def test_localhost_hosts_return_true(self, host: str) -> None:
        """Test that localhost addresses are correctly identified."""
        assert is_localhost(host) is True

    @pytest.mark.parametrize(
        "host",
        [
            # Production hosts
            "api.x.ai",
            "api.x.ai:443",
            "management-api.x.ai",
            "management-api.x.ai:443",
            # Other remote hosts
            "example.com",
            "example.com:8080",
            "192.168.1.1",
            "192.168.1.1:8080",
            "10.0.0.1",
            "10.0.0.1:3000",
            # Edge cases that look similar but are not localhost
            "localhost.example.com",
            "localhost.example.com:8080",
            "notlocalhost",
            "notlocalhost:8080",
            "my-localhost",
            "127.0.0.2",  # Not loopback
            "127.0.0.2:8080",
            # IPv6 non-loopback
            "[2001:db8::1]",
            "[2001:db8::1]:8080",
            "[fe80::1]",
        ],
    )
    def test_non_localhost_hosts_return_false(self, host: str) -> None:
        """Test that non-localhost addresses are correctly rejected."""
        assert is_localhost(host) is False

    def test_empty_string_returns_false(self) -> None:
        """Test that empty string returns False."""
        assert is_localhost("") is False

    def test_whitespace_only_returns_false(self) -> None:
        """Test that whitespace-only string returns False."""
        assert is_localhost("   ") is False
