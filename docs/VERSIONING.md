# DASP versioning and compatibility

## Three version numbers

| Number | Where | Changes when |
|---|---|---|
| `specVersion` | every envelope, `"0.1"` | a breaking change to the envelope or to a core payload's meaning |
| `payloadVersion` | every envelope, `1` | a breaking change to that kind's payload |
| release tag | this repository, `v0.1.0-alpha.N` | any change to `schemas/` or `fixtures/` |

Nodes negotiate `specVersion` in `node.hello` / `node.welcome`. Release tags are for implementations that vendor or pin the schemas; they never appear on the wire.

## What an alpha promises

- Within the `v0.1.0-alpha` series, `specVersion` stays `"0.1"`.
- A later alpha may add schemas, add optional fields, and add fixtures. A message that is valid at one alpha stays valid at the next, with one exception: a kind that had no payload schema gets one, and payloads of that kind are then checked.
- Any other narrowing (a new required field, a removed enum value, a tighter pattern) is called out in the release notes and gets an entry here.
- Schema `$id`s are stable: `https://schemas.dreamawake.ai/dasp/0.1/<file name>`.

## Pinning

Pin a release tag, or vendor `schemas/` and check it against `schemas/SHA256SUMS`. A schema file that does not change keeps its hash across releases, so an implementation can adopt new schemas one at a time.

## Releases

### v0.1.0-alpha.1

Kinds with a payload schema: `node.hello`, `node.welcome`, `node.heartbeat`, `node.goodbye`, `capability.announce`, `event.observed`, `action.request`, `action.cancel`, `action.result`, `state.request`, `state.snapshot`, `protocol.error`. Also `transform.schema.json` for the semantic transform, which capabilities and events reference inside `arguments` and `data`. `ulid.schema.json` and `capability-name.schema.json` hold the two shared string patterns; schemas added from this release on refer to them.

The seven schemas present before this release (`envelope`, `entity-id`, `node-id`, `node-hello-payload`, `action-request-payload`, `action-result-payload`, `event-observed-payload`) are unchanged byte for byte.

Not in this release: `node.offline`, `capability.revoke`, `intent.*`, `stream.*`, exchange-level conformance (idempotency, TTL, heartbeat timeout), and the TypeScript and C++ bindings.
