# Dream Awake DASP Python reference package

This package provides the small, normative-first Python surface for DASP v0.1:

- `DaspValidator` validates a named schema or selects a whole-message schema by `kind`;
- `DaspClient` validates UTF-8 JSON on both sides of an async text transport;
- `connect_websocket` connects with the `dasp.v0.1.json` WebSocket subprotocol;
- `dasp-fixtures` runs the exact language-neutral conformance vectors bundled in the wheel;
- `dasp-validate` validates a JSON file from the command line.

From a repository checkout:

```bash
python -m pip install -e .
dasp-fixtures
dasp-validate fixtures/valid/action-request-look-at.json
```

Install the optional WebSocket transport with:

```bash
python -m pip install -e ".[websocket]"
```

The smallest validated round trip is:

```python
from dasp import connect_websocket

async with await connect_websocket("ws://127.0.0.1:8765/dasp") as client:
    await client.send(message)
    response = await client.receive()
```

The client deliberately does not implement action policy, state authority,
heartbeats, retries, or idempotency. Those remain node/router responsibilities.
