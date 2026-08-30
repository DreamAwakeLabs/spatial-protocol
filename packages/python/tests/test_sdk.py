from __future__ import annotations

import json
import unittest
from pathlib import Path

from dasp import (
    DaspClient,
    DaspTransportError,
    DaspValidationError,
    DaspValidator,
    DASP_WEBSOCKET_SUBPROTOCOL,
    connect_websocket,
    run_fixtures,
)


ROOT = Path(__file__).resolve().parents[3]
VALID_FIXTURE = ROOT / "fixtures/valid/action-request-look-at.json"
INVALID_FIXTURE = ROOT / "fixtures/invalid/action-request-missing-ttl.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class MemoryTransport:
    def __init__(self, incoming: list[str | bytes] | None = None) -> None:
        self.incoming = list(incoming or [])
        self.sent: list[str] = []
        self.closed = False

    async def send(self, data: str) -> None:
        self.sent.append(data)

    async def recv(self) -> str | bytes:
        return self.incoming.pop(0)

    async def close(self) -> None:
        self.closed = True


class ValidatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validator = DaspValidator.from_default_resources()

    def test_validates_core_message_by_kind(self) -> None:
        self.validator.validate_message(load_json(VALID_FIXTURE))

    def test_rejects_invalid_core_message(self) -> None:
        with self.assertRaises(DaspValidationError):
            self.validator.validate_message(load_json(INVALID_FIXTURE))

    def test_allows_namespaced_extension_kind_as_envelope(self) -> None:
        message = load_json(VALID_FIXTURE)
        message["kind"] = "x.dreamawake.experimental"
        self.validator.validate_message(message)

    def test_rejects_unknown_unprefixed_kind(self) -> None:
        message = load_json(VALID_FIXTURE)
        message["kind"] = "future.message"
        with self.assertRaises(DaspValidationError):
            self.validator.validate_message(message)

    def test_runs_shared_fixture_manifest(self) -> None:
        summary = run_fixtures(self.validator, ROOT / "fixtures")
        self.assertTrue(summary.passed)
        self.assertEqual(summary.total, summary.valid + summary.invalid)
        self.assertGreaterEqual(summary.valid, 20)
        self.assertGreaterEqual(summary.invalid, 20)


class ClientTest(unittest.IsolatedAsyncioTestCase):
    async def test_validates_send_and_receive(self) -> None:
        message = load_json(VALID_FIXTURE)
        transport = MemoryTransport([json.dumps(message)])
        client = DaspClient(transport)

        await client.send(message)
        received = await client.receive()

        self.assertEqual(received, message)
        self.assertEqual(json.loads(transport.sent[0]), message)

    async def test_rejects_binary_frame(self) -> None:
        client = DaspClient(MemoryTransport([b"{}"]))
        with self.assertRaises(DaspTransportError):
            await client.receive()

    async def test_context_manager_closes_transport(self) -> None:
        transport = MemoryTransport()
        async with DaspClient(transport):
            pass
        self.assertTrue(transport.closed)

    async def test_websocket_round_trip(self) -> None:
        try:
            from websockets.asyncio.server import serve
        except ImportError:
            self.skipTest("websocket extra is not installed")

        message = load_json(VALID_FIXTURE)

        async def echo(connection) -> None:
            self.assertEqual(connection.subprotocol, DASP_WEBSOCKET_SUBPROTOCOL)
            await connection.send(await connection.recv())

        async with serve(
            echo,
            "127.0.0.1",
            0,
            subprotocols=[DASP_WEBSOCKET_SUBPROTOCOL],
        ) as server:
            port = server.sockets[0].getsockname()[1]
            async with await connect_websocket(f"ws://127.0.0.1:{port}") as client:
                await client.send(message)
                self.assertEqual(await client.receive(), message)

    async def test_websocket_requires_dasp_subprotocol(self) -> None:
        try:
            from websockets.asyncio.server import serve
        except ImportError:
            self.skipTest("websocket extra is not installed")

        async def wait_until_closed(connection) -> None:
            await connection.wait_closed()

        async with serve(wait_until_closed, "127.0.0.1", 0) as server:
            port = server.sockets[0].getsockname()[1]
            with self.assertRaises(DaspTransportError):
                await connect_websocket(f"ws://127.0.0.1:{port}")
