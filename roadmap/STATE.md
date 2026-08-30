# DASP implementation state

This file is the ground-truth implementation queue. Update it only when repository reality changes. A scaffold is not completion.

| ID | Status | Deliverable | Depends on |
|---|---|---|---|
| PROTO-00 | ✅ done | Repository bootstrap, Apache-2.0, canonical spec, agent rules | — |
| NARR-DRAFT | ✅ done | Non-binding provider-neutral Narrative Runtime Profile vocabulary draft for cross-provider alignment | PROTO-00 |
| PROTO-01 | ✅ done | Verify/finalize entity IDs + envelope schemas and RED/green fixtures | PROTO-00 |
| PROTO-02 | ✅ done | Node lifecycle + capability discovery schemas/fixtures | PROTO-01 |
| PROTO-03 | ✅ done | Event + Intent payload schemas and catalogs; explicit participant attribution conventions | PROTO-01 |
| PROTO-04 | ✅ done | Action request/cancel/result schemas; idempotency + TTL fixtures | PROTO-01, PROTO-02 |
| PROTO-05 | ✅ done | Transform/frame/unit + state recovery + stream schemas/fixtures | PROTO-01 |
| PROTO-06 | ✅ done | 20+ language-neutral valid/invalid conformance vectors | PROTO-02, PROTO-03, PROTO-04, PROTO-05 |
| PROTO-07 | ✅ done | Python validator/reference client + fixture runner | PROTO-06 |
| PROTO-08 | ✅ done | TypeScript validator/client + same fixtures | PROTO-06 |
| PROTO-09 | ✅ done | C++/Unreal-friendly model/validator strategy + same fixtures | PROTO-06 |
| PROTO-10 | ⬜ pending | Tag `v0.1.0-alpha.1`; compatibility/versioning notes | PROTO-07, PROTO-08, PROTO-09 |
| NARR-00 | ⬜ pending | Ratify provider-neutral Narrative Runtime Profile design against at least two provider/runtime perspectives | PROTO-10, NARR-DRAFT |
| NARR-01 | ⬜ pending | Persona/utterance/addressing/perception/quest-state profile schemas + fixtures | NARR-00 |

## Immediate next row

`PROTO-10`

`PROTO-09` isolates portable C++20 value types from a UTF-8 validation interface,
provides a pinned Draft 2020-12 jsoncons adapter, and runs the exact shared
fixture manifest. The Unreal mapping and exception boundary are documented.

`PROTO-10` is the release gate: merge the stack, record compatibility notes, and
tag `v0.1.0-alpha.1`.

The Narrative Runtime Profile draft is intentionally non-normative until `NARR-00`/`NARR-01`; it exists now to align provider vocabulary without blocking core alpha work.
