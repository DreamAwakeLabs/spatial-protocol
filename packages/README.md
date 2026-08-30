# DASP language bindings

v0.1 bindings:

- `python/` — installable reference validator, async client, optional WebSocket adapter, and shared-fixture runner
- `typescript/` — runtime-neutral validator/client core with Node resource and CLI adapters
- `cpp/` — portable C++ models/validation helpers usable by Unreal adapters

Bindings consume the canonical schemas and run the shared fixture corpus. They must not become independent sources of protocol truth.
