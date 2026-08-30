from __future__ import annotations

from typing import Any

from .client import DaspClient, DaspTransportError
from .validation import DaspValidator


DASP_WEBSOCKET_SUBPROTOCOL = "dasp.v0.1.json"


async def connect_websocket(
    uri: str,
    validator: DaspValidator | None = None,
    **connect_options: Any,
) -> DaspClient:
    """Connect a validated client with the DASP v0.1 WebSocket subprotocol."""

    try:
        from websockets.asyncio.client import connect
    except ImportError as error:
        raise RuntimeError(
            'WebSocket support requires `pip install "dreamawake-dasp[websocket]"`'
        ) from error

    if "subprotocols" in connect_options:
        raise TypeError("connect_websocket manages the WebSocket subprotocol")

    validator = validator or DaspValidator.from_default_resources()
    connection = await connect(
        uri,
        subprotocols=[DASP_WEBSOCKET_SUBPROTOCOL],
        **connect_options,
    )
    if connection.subprotocol != DASP_WEBSOCKET_SUBPROTOCOL:
        await connection.close()
        raise DaspTransportError(
            f"server did not negotiate {DASP_WEBSOCKET_SUBPROTOCOL}"
        )
    return DaspClient(connection, validator)
