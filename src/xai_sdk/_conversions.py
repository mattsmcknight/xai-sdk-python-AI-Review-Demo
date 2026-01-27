"""Internal conversion utilities for proto types.

This module centralizes common conversion functions used across the SDK
to convert between Python types and protobuf types. These are internal
utilities and not part of the public API.
"""
import datetime
from typing import Optional

from google.protobuf.timestamp_pb2 import Timestamp


def datetime_to_timestamp(dt: Optional[datetime.datetime]) -> Optional[Timestamp]:
    """Converts a Python datetime to a protobuf Timestamp.

    Args:
        dt: The datetime to convert, or None.

    Returns:
        A Timestamp proto if dt is not None, otherwise None.
    """
    if dt is None:
        return None
    ts = Timestamp()
    ts.FromDatetime(dt)
    return ts


def timestamp_to_datetime(ts: Optional[Timestamp]) -> Optional[datetime.datetime]:
    """Converts a protobuf Timestamp to a Python datetime.

    Args:
        ts: The Timestamp to convert, or None.

    Returns:
        A datetime if ts is not None and has a valid value, otherwise None.
    """
    if ts is None:
        return None
    return ts.ToDatetime()
