# DASP core type catalogs

The v0.1 catalogs assign portable meaning and participant-attribution policy to
shared event and intent type names. They are not closed enums: conforming systems
may use other valid dotted names, and experimental/private names begin with `x.`.

`participantAttribution` has two values:

- `required`: the payload must include an explicit `participantId`;
- `optional`: include `participantId` when the event or intent is scoped to a
  participant; omit it when the fact/outcome is genuinely shared or global.

Participant identity is never inferred from the envelope source, target, node,
session, transport connection, or provider-native session.

Catalog entries must have unique `type` values. Repository tests validate every
name against the corresponding JSON Schema and ensure all `participant.*` types
require explicit attribution.
