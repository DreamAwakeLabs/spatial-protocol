"""Dream Awake Spatial Protocol Python reference package."""

from .client import DaspClient, DaspTransportError, JsonTextTransport
from .fixtures import FixtureFailure, FixtureSummary, run_fixtures
from .validation import DaspValidationError, DaspValidator, ValidationIssue
from .websocket import DASP_WEBSOCKET_SUBPROTOCOL, connect_websocket

__all__ = [
    "DaspClient",
    "DaspTransportError",
    "DaspValidationError",
    "DaspValidator",
    "DASP_WEBSOCKET_SUBPROTOCOL",
    "FixtureFailure",
    "FixtureSummary",
    "JsonTextTransport",
    "ValidationIssue",
    "connect_websocket",
    "run_fixtures",
]

__version__ = "0.1.0a0"
