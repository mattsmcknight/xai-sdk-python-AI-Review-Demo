"""Tests for package structure and type hints compliance."""

import os
from pathlib import Path

import pytest


class TestPyTypedMarker:
    """Tests for PEP 561 py.typed marker."""

    def test_py_typed_marker_exists(self):
        """The py.typed marker file should exist for PEP 561 compliance."""
        # Get the package directory
        import xai_sdk

        package_dir = Path(xai_sdk.__file__).parent
        py_typed_path = package_dir / "py.typed"

        assert py_typed_path.exists(), f"py.typed marker not found at {py_typed_path}"

    def test_py_typed_marker_is_empty_or_marker(self):
        """The py.typed file should be empty or contain only a marker comment."""
        import xai_sdk

        package_dir = Path(xai_sdk.__file__).parent
        py_typed_path = package_dir / "py.typed"

        content = py_typed_path.read_text()
        # py.typed can be empty or contain comments
        assert content == "" or content.startswith("#"), "py.typed should be empty or contain only comments"


class TestAllDeclarations:
    """Tests for __all__ declarations in public modules."""

    def test_chat_module_has_all(self):
        """chat.py should have __all__ defined."""
        from xai_sdk import chat

        assert hasattr(chat, "__all__"), "chat module should have __all__ defined"
        assert isinstance(chat.__all__, list), "__all__ should be a list"
        assert len(chat.__all__) > 0, "__all__ should not be empty"

    def test_files_module_has_all(self):
        """files.py should have __all__ defined."""
        from xai_sdk import files

        assert hasattr(files, "__all__"), "files module should have __all__ defined"
        assert isinstance(files.__all__, list), "__all__ should be a list"
        assert len(files.__all__) > 0, "__all__ should not be empty"

    def test_collections_module_has_all(self):
        """collections.py should have __all__ defined."""
        from xai_sdk import collections

        assert hasattr(collections, "__all__"), "collections module should have __all__ defined"
        assert isinstance(collections.__all__, list), "__all__ should be a list"
        assert len(collections.__all__) > 0, "__all__ should not be empty"

    def test_search_module_has_all(self):
        """search.py should have __all__ defined."""
        from xai_sdk import search

        assert hasattr(search, "__all__"), "search module should have __all__ defined"
        assert isinstance(search.__all__, list), "__all__ should be a list"
        assert len(search.__all__) > 0, "__all__ should not be empty"

    def test_tools_module_has_all(self):
        """tools.py should have __all__ defined."""
        from xai_sdk import tools

        assert hasattr(tools, "__all__"), "tools module should have __all__ defined"
        assert isinstance(tools.__all__, list), "__all__ should be a list"
        assert len(tools.__all__) > 0, "__all__ should not be empty"

    def test_chat_all_exports_exist(self):
        """All items in chat.__all__ should exist in the module."""
        from xai_sdk import chat

        for name in chat.__all__:
            assert hasattr(chat, name), f"chat.{name} listed in __all__ but not found"

    def test_files_all_exports_exist(self):
        """All items in files.__all__ should exist in the module."""
        from xai_sdk import files

        for name in files.__all__:
            assert hasattr(files, name), f"files.{name} listed in __all__ but not found"

    def test_collections_all_exports_exist(self):
        """All items in collections.__all__ should exist in the module."""
        from xai_sdk import collections

        for name in collections.__all__:
            assert hasattr(collections, name), f"collections.{name} listed in __all__ but not found"

    def test_search_all_exports_exist(self):
        """All items in search.__all__ should exist in the module."""
        from xai_sdk import search

        for name in search.__all__:
            assert hasattr(search, name), f"search.{name} listed in __all__ but not found"

    def test_tools_all_exports_exist(self):
        """All items in tools.__all__ should exist in the module."""
        from xai_sdk import tools

        for name in tools.__all__:
            assert hasattr(tools, name), f"tools.{name} listed in __all__ but not found"


class TestMainPackageExports:
    """Tests for main package __all__ exports."""

    def test_main_package_has_all(self):
        """xai_sdk should have __all__ defined."""
        import xai_sdk

        assert hasattr(xai_sdk, "__all__"), "xai_sdk should have __all__ defined"
        assert isinstance(xai_sdk.__all__, list), "__all__ should be a list"

    def test_main_package_exports_clients(self):
        """Main package should export Client and AsyncClient."""
        import xai_sdk

        assert "Client" in xai_sdk.__all__
        assert "AsyncClient" in xai_sdk.__all__

    def test_main_package_exports_version(self):
        """Main package should export __version__."""
        import xai_sdk

        assert "__version__" in xai_sdk.__all__
        assert hasattr(xai_sdk, "__version__")

    def test_all_exports_accessible(self):
        """All items in xai_sdk.__all__ should be accessible."""
        import xai_sdk

        for name in xai_sdk.__all__:
            assert hasattr(xai_sdk, name), f"xai_sdk.{name} listed in __all__ but not found"
