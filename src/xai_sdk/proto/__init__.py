"""Protobuf module imports with version-specific handling.

This module provides a unified interface to protobuf-generated code while
supporting multiple protobuf runtime versions. The version branching is
necessary because:

1. Protobuf v5 and v6 have breaking API changes in generated Python code
2. Different users may have different protobuf versions installed
3. Generated code must match the installed protobuf runtime version

The SDK ships with pre-generated code for both v5 and v6 in separate
subdirectories (proto/v5/ and proto/v6/). At import time, this module
detects the installed protobuf version and imports from the appropriate
subdirectory.

Supported versions:
- protobuf v5.x: Uses proto/v5/ generated code
- protobuf v6.x: Uses proto/v6/ generated code

If you encounter import errors, ensure your protobuf version is compatible:
    pip install 'protobuf>=5,<7'
"""
from packaging import version

import google.protobuf

if version.parse(google.protobuf.__version__).major == 5:
    from .v5 import (
        auth_pb2,
        auth_pb2_grpc,
        batch_pb2,
        batch_pb2_grpc,
        chat_pb2,
        chat_pb2_grpc,
        collections_pb2,
        collections_pb2_grpc,
        deferred_pb2,
        deferred_pb2_grpc,
        documents_pb2,
        documents_pb2_grpc,
        embed_pb2,
        embed_pb2_grpc,
        files_pb2,
        files_pb2_grpc,
        image_pb2,
        image_pb2_grpc,
        models_pb2,
        models_pb2_grpc,
        sample_pb2,
        sample_pb2_grpc,
        shared_pb2,
        tokenize_pb2,
        tokenize_pb2_grpc,
        types_pb2,
        usage_pb2,
    )
elif version.parse(google.protobuf.__version__).major == 6:
    from .v6 import (
        auth_pb2,
        auth_pb2_grpc,
        batch_pb2,
        batch_pb2_grpc,
        chat_pb2,
        chat_pb2_grpc,
        collections_pb2,
        collections_pb2_grpc,
        deferred_pb2,
        deferred_pb2_grpc,
        documents_pb2,
        documents_pb2_grpc,
        embed_pb2,
        embed_pb2_grpc,
        files_pb2,
        files_pb2_grpc,
        image_pb2,
        image_pb2_grpc,
        models_pb2,
        models_pb2_grpc,
        sample_pb2,
        sample_pb2_grpc,
        shared_pb2,
        tokenize_pb2,
        tokenize_pb2_grpc,
        types_pb2,
        usage_pb2,
    )
else:
    raise ValueError(
        f"Unsupported protobuf version: {google.protobuf.__version__}. "
        "The xAI SDK requires protobuf version 5.x or 6.x. "
        "Please upgrade your protobuf installation: pip install 'protobuf>=5,<7' "
        "or ensure your environment uses a compatible version."
    )