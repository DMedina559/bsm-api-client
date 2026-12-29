# src/bsm_api_client/__init__.py
"""Python client library for the Bedrock Server Manager API."""

import logging
from importlib import metadata

from .api_client import BedrockServerManagerApi
from .client_base import DEFAULT_API_VERSION
from .exceptions import (
    APIError,
    APIServerSideError,
    AuthError,
    CannotConnectError,
    InvalidInputError,
    NotFoundError,
    OperationFailedError,
    ServerNotFoundError,
    ServerNotRunningError,
    UnsupportedApiVersionError,
)
from .openapi import (
    ApiCapabilities,
    ApiOperation,
    DiscoveredOperation,
    compatibility_report,
    diff_schemas,
    schema_fingerprint,
)
from .websocket_client import WebSocketClient

__all__ = [
    "BedrockServerManagerApi",
    "DEFAULT_API_VERSION",
    "DiscoveredOperation",
    "ApiOperation",
    "ApiCapabilities",
    "diff_schemas",
    "compatibility_report",
    "schema_fingerprint",
    "APIError",
    "AuthError",
    "NotFoundError",
    "ServerNotFoundError",
    "ServerNotRunningError",
    "UnsupportedApiVersionError",
    "CannotConnectError",
    "InvalidInputError",
    "OperationFailedError",
    "APIServerSideError",
    "WebSocketClient",
    "__version__",
]

try:
    __version__ = metadata.version(__name__)
except metadata.PackageNotFoundError:
    __version__ = "0.0.0"

# Add a NullHandler to the root logger of the library.
# This prevents log messages from being output by default if the
# consuming application/script doesn't configure logging.
logging.getLogger(__name__).addHandler(logging.NullHandler())
