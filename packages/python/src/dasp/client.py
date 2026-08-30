from __future__ import annotations

import json
from types import TracebackType
from typing import Any, Mapping, Protocol

from .validation import DaspValidator


class JsonTextTransport(Protocol):
    async def send(self, data: str) -> None: ...

    async def recv(self) -> str | bytes: ...

    async def close(self) -> None: ...


class DaspTransportError(RuntimeError):
    pass


class DaspClient:
    """Validation boundary around an asynchronous DASP text transport."""

    def __init__(
        self,
        transport: JsonTextTransport,
        validator: DaspValidator | None = None,
    ) -> None:
        self.transport = transport
        self.validator = validator or DaspValidator.from_default_resources()

    async def send(self, message: Mapping[str, Any]) -> None:
        self.validator.validate_message(message)
        encoded = json.dumps(
            message,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        await self.transport.send(encoded)

    async def receive(self) -> dict[str, Any]:
        encoded = await self.transport.recv()
        if not isinstance(encoded, str):
            raise DaspTransportError("DASP WebSocket messages must use UTF-8 text frames")
        return self.validator.parse_message(encoded)

    async def close(self) -> None:
        await self.transport.close()

    async def __aenter__(self) -> "DaspClient":
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.close()
