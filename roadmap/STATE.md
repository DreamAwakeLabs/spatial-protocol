# DASP implementation state

This file is the ground-truth implementation queue. Update it only when repository reality changes. A scaffold is not completion.

| ID | Status | Deliverable | Depends on |
|---|---|---|---|
| PROTO-00 | ✅ done | Repository bootstrap, Apache-2.0, canonical spec, agent rules | — |
| NARR-DRAFT | ✅ done | Non-binding provider-neutral Narrative Runtime Profile vocabulary draft for cross-provider alignment | PROTO-00 |
| PROTO-01 | ✅ done | Verify/finalize entity IDs + envelope schemas and RED/green fixtures | PROTO-00 |
| PROTO-02 | 🔶 partial | Node lifecycle + capability discovery schemas/fixtures. Done: `node.hello`/`welcome`/`heartbeat`/`goodbye`, `capability.announce`. Remaining: `node.offline`, `capability.revoke` | PROTO-01 |
| PROTO-03 | 🔶 partial | Event + Intent payload schemas and catalogs; explicit participant attribution conventions. Done: `event.observed`. Remaining: intents, catalogs, attribution conventions | PROTO-01 |
| PROTO-04 | 🔶 partial | Action request/cancel/result schemas; idempotency + TTL fixtures. Done: the three schemas and their fixtures. Remaining: idempotency and TTL are behaviours a single-message fixture cannot prove; they need the exchange vectors of PROTO-07 | PROTO-01, PROTO-02 |
| PROTO-05 | 🔶 partial | Transform/frame/unit schemas + stream descriptor. Done: `transform.schema.json`. Remaining: stream descriptor | PROTO-01 |
| PROTO-06 | ✅ done | 20+ language-neutral valid/invalid conformance vectors (44, for the alpha.1 kinds; each later schema adds its own) | PROTO-01 |
| PROTO-06S | ✅ done | State request/snapshot and `protocol.error` payload schemas + fixtures | PROTO-01 |
| PROTO-07 | 🔶 partial | Python validator/reference client + fixture runner. Done: validator and runner (`packages/python`), run in CI. Remaining: reference client, two-node exchange vectors | PROTO-06 |
| PROTO-08 | ⬜ pending | TypeScript validator/client + same fixtures | PROTO-06 |
| PROTO-09 | ⬜ pending | C++/Unreal-friendly model/validator strategy + same fixtures | PROTO-06 |
| PROTO-10 | 🔶 proposed | Tag `v0.1.0-alpha.1` on the venue-proven subset (SPEC.md §18); compatibility/versioning notes in `docs/VERSIONING.md`. The tag is the owner's to push | PROTO-01, PROTO-06, PROTO-06S |
| PROTO-11 | ⬜ pending | Tag `v0.1.0-alpha.2`: the remaining kinds, exchange vectors and bindings | PROTO-02, PROTO-03, PROTO-04, PROTO-05, PROTO-07, PROTO-08, PROTO-09 |
| NARR-00 | ⬜ pending | Ratify provider-neutral Narrative Runtime Profile design against at least two provider/runtime perspectives | PROTO-11, NARR-DRAFT |
| NARR-01 | ⬜ pending | Persona/utterance/addressing/perception/quest-state profile schemas + fixtures | NARR-00 |

## Immediate next row

`PROTO-10` (the owner tags), then `PROTO-02` through `PROTO-05` remainders.

The seven schemas that existed before alpha.1 are byte-for-byte unchanged, so a node that vendored them by hash stays valid. They are exercised by a production node and by the fixture corpus, but have **not** had the cross-language review of PROTO-08/09.

The Narrative Runtime Profile draft is intentionally non-normative until `NARR-00`/`NARR-01`; it exists now to align provider vocabulary without blocking core alpha work.
