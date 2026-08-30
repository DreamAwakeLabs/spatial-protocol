# Dream Awake Spatial Protocol (DASP) v0.1

**Status:** pre-alpha / normative design, executable schemas still under verification  
**Encoding:** UTF-8 JSON  
**Initial transport profile:** WebSocket  
**Schema source of truth:** JSON Schema 2020-12  
**License:** Apache-2.0

DASP is an application-level protocol for connecting realtime runtimes, narrative systems, XR clients, robots, media systems, sensors, and simulators without coupling any participant to another participant's implementation technology.

The platform-neutrality rule in `docs/PLATFORM-NEUTRALITY.md` is binding.

## 1. Goals

DASP v0.1 defines:

1. node presence and lifecycle;
2. capability discovery;
3. typed semantic events;
4. typed semantic intents;
5. concrete action requests;
6. action acceptance, progress, completion, failure, and cancellation;
7. state snapshot request/response;
8. high-rate stream advertisement/reference;
9. tracing and causality;
10. session scoping;
11. expiry, retry, and idempotency semantics;
12. protocol/version negotiation;
13. extension and authorization hooks.

DASP intentionally does **not** define raw media framing, Unreal replication, robot servo commands, MIDI timing, render synchronization, or vendor-specific tracking APIs.

## 2. Message families

Core message kinds use dotted lowerCamelCase:

```text
node.hello
node.welcome
node.heartbeat
node.goodbye
node.offline
capability.announce
capability.revoke
event.observed
intent.proposed
intent.result
action.request
action.cancel
action.result
state.request
state.snapshot
stream.announce
stream.revoke
protocol.error
```

Private/experimental kinds, event types, fields, or capabilities MUST be explicitly namespaced under `x.` until promoted to the shared protocol, for example `x.dreamawake.experimental.hologram.setPhase`.

## 3. IDs

Entity IDs use:

```text
<namespace>:<opaque-id>
```

Reserved v0.1 namespaces include:

```text
installation
session
node
frame
visitor
participant
persona
embodiment
character
robot
object
zone
surface
sensor
scene
quest
cue
stream
```

Normative syntax:

```regex
^[a-z](?:[a-z0-9-]{0,61}[a-z0-9])?:[A-Za-z0-9][A-Za-z0-9._~-]{0,127}$
```

The namespace is 1-63 lowercase ASCII characters, begins with a letter, and
ends with a letter or digit. The opaque identifier is 1-128 ASCII characters, is case-sensitive, and is not
normalized by DASP. Producers MUST preserve an identifier byte-for-byte;
consumers MUST NOT infer identity from capitalization, percent encoding, or a
provider-native identifier.

Fields with a narrower identity axis use a namespace-specific schema. In v0.1,
`source` and `target` are `node:` IDs and `sessionId` is a `session:` ID. A
generic entity reference uses the broader entity-ID schema. This prevents a
participant, persona, or sensor identifier from accidentally being treated as a
node or experience session.

Static authored entities SHOULD use stable readable slugs. Dynamic entities SHOULD use ULIDs.

DASP fields specified as ULIDs use the canonical 26-character uppercase
Crockford Base32 representation. The first character is restricted to `0`-`7`
so the value fits the ULID 128-bit range. ULID-valued fields do not accept
lowercase or the ambiguous characters `I`, `L`, `O`, or `U`.

### 3.1 Identity axes

DASP keeps these identities distinct:

- **node**: a connected runtime/process/device;
- **session**: an experience-instance scope for related traffic;
- **participant**: a human/player/agent participating in that experience;
- **persona**: a narrative character/personality;
- **embodiment**: a concrete visual, robotic, or audio body used to present a persona.

A DASP session MAY contain multiple participants, runtime nodes, personas, and embodiments. DASP MUST NOT infer participant identity from a socket, node, or provider session. Provider-specific session identifiers are adapter-private mappings and are not canonical DASP identity.

## 4. Coordinate frames and units

Cross-system geometry MUST identify a frame of reference. DASP semantic
transforms are right-handed and use meters. A coordinate-frame descriptor
declares its `frameId`, optional parent, up axis, and canonical unit so a receiver
does not need to infer conventions from the producer platform. The recommended
canonical installation frame is:

```text
frame:installation
```

For new installations it is Z-up, right-handed, and measured in meters. Adapters
MUST convert native units, handedness, axes, and quaternion conventions at their
boundaries.

A semantic transform is represented as:

```json
{
  "frameId": "frame:installation",
  "positionM": { "x": 1.2, "y": -0.4, "z": 1.7 },
  "rotation": { "x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0 }
}
```

Core physical values use SI units. Field names SHOULD carry unit suffixes when ambiguity is plausible, such as `distanceM`, `speedMps`, `durationMs`, and `frequencyHz`.

Rotation quaternions use `(x, y, z, w)` order and MUST be normalized to unit
length within `1e-6`; `q` and `-q` describe the same rotation. JSON Schema
constrains component ranges, while conformance code enforces normalization.
Core transforms intentionally omit scale.

High-rate poses are not DASP control messages. They use a stream transport whose
descriptor declares frame and units.

## 5. Envelope

Every control message uses the same envelope:

```json
{
  "specVersion": "0.1",
  "messageId": "01K3S94Y3FCQEC33BHE3G6EVDA",
  "kind": "event.observed",
  "sessionId": "session:01K3S90TE6CK8TEKFG7JK0B5AA",
  "source": "node:unreal-primary",
  "target": "node:narrative-adapter",
  "timestamp": "2026-08-16T23:45:12.482Z",
  "sequence": 184,
  "traceId": "01K3S94XQVAGKMX9MVDJKX8QYJ",
  "causationId": null,
  "correlationId": null,
  "ttlMs": null,
  "payloadVersion": 1,
  "payload": {},
  "extensions": {}
}
```

Required fields are `specVersion`, `messageId`, `kind`, `source`, `timestamp`, `payloadVersion`, and `payload`.

`kind` contains at least two dotted lower-camel-style segments, such as
`node.hello` or `action.request`. Experimental/private kinds use the same grammar
and begin with an `x.` namespace.

`source` is the `node:` ID of the producer. If present, `target` is the `node:`
ID of the intended receiver. Transport authentication and routing policy MUST
confirm those claims rather than trusting the envelope alone.

`sessionId` is a `session:` ID. It is required for experience-scoped traffic and may be omitted during initial node registration or installation health operations. `sessionId` names the DASP experience scope; it does not imply one player, one socket, or one provider-native session.

`messageId` is a globally unique canonical ULID. Retransmission of the same
logical message MUST preserve the original message ID. A genuinely new
occurrence or state transition receives a new message ID even if its payload is
identical. Provider adapters SHOULD map a stable DASP event `messageId`
one-to-one onto a provider-native idempotency token where the provider requires
one.

`timestamp` is an RFC 3339 `date-time`. Producers SHOULD emit UTC timestamps
with a `Z` suffix. Consumers MUST honor an explicit numeric offset and compare
instants rather than timestamp strings.

`sequence` is optional and monotonically increasing within a node instance/session scope. It is diagnostic ordering, not a global total order.

`traceId`, `causationId`, and `correlationId`, when non-null, are canonical
ULIDs. `traceId` groups a causal chain. `causationId` is the `messageId` of the
message that directly caused this message. `correlationId` groups an application
workflow when a trace is broader than one request; producers SHOULD use the
initiating message's `messageId` when one exists. JSON Schema validates the ID
shape, while routers and conformance tests enforce relationship semantics that
cannot be expressed by the schema alone.

`ttlMs` is either null or a positive integer measured from `timestamp`. Expired actions and intents MUST NOT begin execution.

`payloadVersion` is a positive integer scoped to `kind`; it versions the payload,
not the envelope or transport.

Top-level schemas are strict. Vendor/private data belongs in `extensions` under
reverse-DNS keys containing at least one dot, such as `com.example.runtime`.
Each extension value is an object and MUST be safely ignorable by clients that
do not understand it.

### 5.1 Pre-alpha compatibility decision

`PROTO-01` ratifies the v0.1 identifier and envelope shapes while the protocol is
still pre-alpha. It intentionally tightens the unratified starter schemas by
requiring namespace-correct session/node IDs, canonical 128-bit ULIDs, dotted
message kinds, RFC 3339 timestamps during conformance validation, and
reverse-DNS extension objects. These changes remain within `specVersion: "0.1"`;
no released DASP version is being broken.

## 6. Node lifecycle

1. A node opens the DASP transport.
2. The transport authenticates it.
3. The node sends `node.hello`.
4. The router validates identity and compatible protocol versions.
5. The router sends `node.welcome` with the negotiated version and heartbeat policy.
6. The node announces capabilities and streams.
7. The node emits heartbeats.
8. The router makes node/capability presence available to authorized peers.

A node MUST NOT execute side-effecting actions from a connection before receiving `node.welcome`.

### 6.1 Hello and version negotiation

`node.hello` contains:

```json
{
  "nodeId": "node:runtime-primary",
  "instanceId": "01K3SA0HMRW2VEJ2DBQ2ZRQV7P",
  "installationId": "installation:example-lab",
  "nodeKind": "runtime",
  "displayName": "Primary Runtime",
  "software": { "name": "example-runtime-node", "version": "0.1.0" },
  "supportedSpecVersions": ["0.1"]
}
```

The hello envelope `source` MUST equal payload `nodeId`. Its
`supportedSpecVersions` list is ordered by producer preference. The router MUST
select a version supported by both peers or reject the handshake. The selected
version appears in `node.welcome.negotiatedSpecVersion`; the welcome envelope
MUST use that same `specVersion`.

`instanceId` is a canonical ULID created for the lifetime of one process/device
runtime instance. It changes on process restart and remains stable across
transport reconnects by that same live instance. A new instance presenting an
existing `nodeId` atomically replaces the old instance: the router removes the
old instance's capabilities before routing new actions and reports the old
instance offline with reason `replaced`.

`installationId` is optional because DASP also supports games, XR sessions, and
headless systems with no physical installation. When present it uses the
`installation:` namespace.

### 6.2 Welcome and heartbeat policy

`node.welcome` confirms the node/instance binding and supplies the negotiated
heartbeat policy:

```json
{
  "nodeId": "node:runtime-primary",
  "instanceId": "01K3SA0HMRW2VEJ2DBQ2ZRQV7P",
  "negotiatedSpecVersion": "0.1",
  "heartbeatIntervalMs": 5000,
  "heartbeatTimeoutMs": 15000
}
```

The welcome envelope `target` and payload `nodeId` MUST identify the hello
source, and the payload `instanceId` MUST equal the hello instance. Both
heartbeat values are positive integers, and `heartbeatTimeoutMs` MUST be greater
than `heartbeatIntervalMs`.

After welcome, the node sends `node.heartbeat` with its current `instanceId` at
the negotiated interval. A router MUST ignore or reject a heartbeat from an
instance that is not the active instance for the authenticated `source`.

### 6.3 Goodbye and offline

`node.goodbye` is a best-effort graceful departure from the active node instance.
Its reason is one of `shutdown`, `restart`, `maintenance`, `replaced`, or
`error`. A lost connection does not fabricate a goodbye.

`node.offline` is a router observation about a node instance, not a message sent
by the offline node. Reasons are `heartbeatTimeout`, `transportClosed`,
`replaced`, `administrative`, `protocolError`, or `unknown`. `lastSeenAt`, when
known, records the latest accepted message or heartbeat instant.

When heartbeat timeout is exceeded, capability availability from that node is revoked before new actions are routed to it.

The same ordering applies to any offline transition: remove the affected
instance's capability availability first, then publish `node.offline`. A later
reconnect must complete hello/welcome and re-announce capabilities.

### 6.4 Cross-field conformance

JSON Schema validates the shape of each lifecycle message. Implementations MUST
also enforce the identity equality, version agreement, active-instance, and
heartbeat ordering rules above. These cross-field rules are normative even when
standard JSON Schema cannot express them.

## 7. Capability discovery

A capability descriptor identifies semantic behavior, not a function name:

```json
{
  "capability": "character.lookAt",
  "capabilityVersion": 1,
  "executorEntityId": "embodiment:mara-wall",
  "concurrency": "replaceByKey",
  "description": "Direct an embodiment's attention toward a semantic target"
}
```

Discovery is not authorization. The router/executor must still enforce policy, actor/target validity, local safety, and capability-specific validation.

A capability is identified within one active node instance by this key:

```text
(capability, capabilityVersion, executorEntityId?)
```

`executorEntityId` is optional. When omitted, the capability is node-level. When
present, it identifies the semantic entity/embodiment/device that executes the
capability without exposing a platform-native object handle.

Capability names contain two or more dotted lower-camel-style segments.
`capabilityVersion` is a positive integer version of that capability's semantic
argument/result contract; it is independent of DASP `specVersion` and envelope
`payloadVersion`.

Every descriptor explicitly declares one concurrency mode:

- `parallel`: independent actions may execute concurrently;
- `serial`: the executor serializes actions for that descriptor;
- `replaceByKey`: a newer action may replace an older action with the same
  `concurrencyKey`, subject to the action contract ratified in `PROTO-04`.

`capability.announce` carries one or more descriptors for the sending
`instanceId`. Descriptors in one announcement MUST have unique capability keys.
Re-delivery with the same envelope `messageId` is the same announcement. A new
announcement for an existing key replaces that descriptor for the active
instance; it does not create another executor.

`capability.revoke` carries one or more capability keys. Revoking a key that is
already absent is an idempotent no-op. A router MUST reject announcements or
revocations whose payload `instanceId` is not the active instance for envelope
`source`.

Descriptor `description` is informational. Private/vendor annotations belong in
namespaced `extensions`, not an unstructured metadata loophole. Neither is
authorization, an inline function signature, or permission for an AI system to
invoke arbitrary runtime methods. Capability-specific arguments remain governed
by their shared semantic contract and local executor validation.

Examples:

```text
character.speak
character.lookAt
character.emote
robot.lookAt
robot.gesture
visual.playCue
audio.playCue
pcg.applyState
music.setIntent
```

## 8. Events

`event.observed` states a fact that a source claims occurred. Events are immutable facts once accepted into a durable event log.

The envelope `messageId` is the event's stable identity; there is no second
payload event ID that could disagree with it. Retrying the same logical fact
MUST preserve `messageId`. A repeated real-world occurrence receives a new
`messageId` even when its payload is identical.

The payload contains:

- `eventType`: a portable dotted semantic name;
- `participantId`: explicit participant attribution when required or known;
- `actorEntityId`: the semantic entity that acted, if one exists;
- `targetEntityId`: the semantic entity affected, if one exists;
- `zoneId`: a `zone:` reference when spatial zone context matters;
- `observerEntityId`: the semantic sensor/observer behind the source node, when
  useful;
- `confidence`: optional observation confidence from 0 through 1;
- `data`: event-type-specific semantic data;
- namespaced `extensions` for safely ignorable private details.

Envelope `source` identifies the producing node. `observerEntityId` does not
replace source identity or authority; it identifies a semantic observer such as
a sensor entity behind an aggregating node. Model names, platform object paths,
and provider-native provenance belong in extensions or local diagnostics.

Examples:

```text
participant.enteredZone
participant.exitedZone
participant.interacted
participant.attentionChanged
object.interacted
scene.entered
world.stateChanged
quest.stateChanged
music.bar
music.sectionChanged
```

Every `participant.*` event and every core event cataloged with required
participant attribution MUST carry `participantId`. `object.interacted` requires
it because an object interaction without the responsible participant cannot
ground multiplayer narrative/game state safely. `actorEntityId` may equal the
participant ID, but it does not replace the explicit participant axis.

For catalog types whose attribution is optional, include `participantId` when
the fact is participant-scoped and omit it only when the fact is genuinely
shared/global. Consumers MUST NOT infer participant identity from `source`,
`target`, transport connection, node identity, session membership, persona, or
provider-native session.

Events MAY carry provenance and confidence. Confidence never turns a speculative observation into authority; downstream policy decides what evidence is sufficient.

A physical/game runtime should be authoritative for facts it directly executes or senses, such as collision, object pickup, zone entry, device completion, and transforms.

`catalogs/event-types.v0.1.json` is the shared v0.1 catalog. It assigns meaning
and participant-attribution policy to core names without turning the catalog
into a closed enum. Other valid dotted names are allowed; experimental/private
names begin with `x.`.

## 9. Intents

`intent.proposed` represents a desired semantic outcome that still requires planning or execution selection.

Examples include "increase musical tension", "engage the visitor", or "make the north wall feel unstable".

An intent is not proof that anything happened. It must resolve into actions, a refusal, or a no-op result.

Use an action instead when the intended executor and capability are already known.

`intent.proposed` contains a stable logical `intentId`, portable `intentType`,
optional explicit `participantId`, optional proposer/target entity references,
priority from 0 through 100, and type-specific semantic `data`. Every
`participant.*` intent requires `participantId`; other catalog types include it
whenever the desired outcome is participant-scoped. Envelope TTL determines
whether planning/execution may begin.

`intent.result` refers to the logical `intentId` and reports one of:

```text
accepted
rejected
planned
completed
failed
noOp
cancelled
expired
```

`accepted` means the receiver accepted responsibility for resolving the intent;
it does not mean the desired outcome happened. `planned` may include the unique
logical `actionIds` created to pursue it. Terminal statuses are `rejected`,
`completed`, `failed`, `noOp`, `cancelled`, and `expired`. A stable machine code
is required; human-readable messages are optional.

Results SHOULD use envelope `causationId` to reference the message that directly
caused them and `correlationId` to preserve the broader workflow. Actual physical
or runtime truth still comes from terminal action results and authoritative
events, not from an intent result claiming success without grounding.

`catalogs/intent-types.v0.1.json` is the shared v0.1 intent catalog. Like the
event catalog, it is extensible rather than an enum and records explicit
participant-attribution policy.

## 10. Actions

`action.request` asks an executor to perform a declared capability. The payload includes a stable `actionId`, capability name/version, optional executor and target entities, validated arguments, priority, and optional concurrency key.

Every action request envelope MUST carry a positive `ttlMs`. Every accepted
action MUST produce exactly one logical terminal result. DASP v0.1 does not offer
a fire-and-forget flag: external side effects without observable grounding are
not conforming actions.

An LLM or narrative system MUST NOT request arbitrary engine method names, robot SDK calls, UObject paths, or script fragments. It requests semantic capabilities.

Executors validate locally before side effects.

### Idempotency

`actionId` is a globally unique canonical ULID identifying one logical action.
The executor stores enough action state to suppress duplicates across transport
retries/reconnects for the supported session lifetime.

On receipt, an executor applies this order:

1. If `actionId` is known and the semantic request matches, do not execute again;
   return/replay the known current or terminal result.
2. If `actionId` is known but capability, version, source/session, executor,
   target, arguments, or other execution semantics differ, reject it with code
   `idempotencyConflict`; never reinterpret the existing action ID.
3. If `actionId` is new, enforce TTL and local validation before any side effect.

An exact retransmission preserves both `messageId` and `actionId`. Duplicate
safety MUST still key on `actionId` so a malformed client cannot cause a second
side effect merely by changing the envelope ID.

### TTL

An action expires at envelope `timestamp + ttlMs`. A never-seen action at or
after that instant MUST be rejected before execution with terminal status
`rejected` and code `expired`.

Known actions are looked up before TTL evaluation so a late duplicate can replay
known state instead of being misreported as an unexecuted expiration. TTL is an
admission deadline; it does not automatically cancel an action that started in
time. Capability/local execution deadlines may later produce `timedOut`.

### Results

`action.result` status values are:

```text
accepted
rejected
started
progress
completed
failed
cancelled
timedOut
```

A result tells the requester what actually happened. `accepted` is not equivalent to `completed`.

`accepted`, `started`, and `progress` are non-terminal. `rejected`, `completed`,
`failed`, `cancelled`, and `timedOut` are terminal. An executor may transition
directly from request to a terminal result. It MUST NOT emit a different logical
terminal result after reaching a terminal state.

Only `progress` results contain the numeric `progress` field, from 0 through 1.
All results carry a stable machine `code`. Result envelopes target the requester,
set `correlationId` to the original action-request message ID, and set
`causationId` to the request/cancel/result message that directly caused them.

Re-delivery of a previously emitted logical result preserves its original
`messageId`. This makes result consumption idempotent just like requests.

Recommended stable error codes include `invalidArguments`, `capabilityUnavailable`, `targetUnavailable`, `unauthorized`, `expired`, `idempotencyConflict`, `busy`, `safetyRejected`, `executionFailed`, and `cancelled`.

Every action produces a terminal result so narrative/world state remains grounded in reality.

## 11. Cancellation and concurrency

`action.cancel` targets the executor, carries the original `actionId`, and uses
the original action-request message ID as `correlationId`. Cancellation is
best-effort unless the capability contract says otherwise.

If cancellation succeeds, the executor emits terminal `cancelled`. If the action
already reached a terminal state, it replays that known terminal result. If the
action cannot be stopped safely, it continues and eventually reports what
actually happened; receiving a cancel message never fabricates `cancelled`.

Capabilities declare `parallel`, `serial`, or `replaceByKey` concurrency during
discovery. Under `replaceByKey`, a newer accepted action with the same
`concurrencyKey` requests cancellation/supersession of the older action. The old
action still receives its own terminal result, normally `cancelled` with code
`superseded`. Executors define safe interruption points locally.

Priority and concurrency never bypass authorization, safety, TTL, argument
validation, or idempotency.

## 12. State recovery

DASP supports `state.request` and `state.snapshot` so a reconnecting or newly joined node can recover authoritative projections without replaying every historical message.

`state.request` is targeted, carries a positive TTL, and has a stable logical
`requestId`. The requester names a `stateType`, may constrain an entity scope,
and may provide its minimum acceptable revision.

Snapshots identify the authority, scope, state payload version, capture time,
and a non-negative revision. Revisions MUST increase monotonically within a
`(source node, state type, scope)` stream. Consumers MUST ignore an older
revision after observing a newer one in the same stream.

A snapshot may be sent in response to a request or proactively. A response
copies the logical `requestId`, targets the requester, and uses the request
message ID for `correlationId`; `causationId` identifies the message that
directly caused the response. An unsolicited snapshot omits `requestId` and
need not be targeted.

DASP does not prescribe a global state database. Each subsystem owns its authoritative domain and exposes the projections other nodes need.

## 13. Streams and media

DASP control traffic MUST NOT become a media pipe. `stream.announce` advertises
a high-rate stream and how to consume it; stream bytes remain out of band.

Examples of side channels:

- WebRTC for camera/audio;
- NDI or shared-memory/video transport for textures;
- Live Link or platform tracking APIs for high-rate pose;
- OSC for dense low-latency scalar control when appropriate;
- device-native protocols for timing-critical hardware.

Each descriptor carries a stable `streamId`, semantic stream type, source entity,
transport, endpoint, and format. Spatial or numeric streams SHOULD also declare
their frame, field-level units, and nominal sample rate. Transport and format
strings are portable opaque identifiers; they do not authorize access. Endpoints
and extensions MUST NOT contain reusable credentials or secrets.

Announcements and revocations bind to the sender's active node `instanceId`.
Re-announcing the same stream ID from that instance replaces its descriptor.
Revoking an unknown stream is a no-op, and node-offline processing removes every
stream owned by that instance. DASP events and actions may refer to a stream ID,
but never embed the high-rate stream itself.

### 13.1 Protocol errors

`protocol.error` reports a rejected or malformed DASP control message to its
sender. It is always targeted and carries a stable machine `code` plus an
explicit `retryable` decision. When an error concerns a parsed message, the
payload SHOULD include `relatedMessageId`, and the envelope SHOULD use that ID
for correlation/causation as appropriate. Error details MUST be safe to disclose
to the target and MUST NOT include credentials, stack traces, or private
provider/runtime internals.

## 14. Narrative Runtime Profile

The core protocol remains story-engine neutral. A Narrative Runtime Profile will standardize portable concepts such as persona identity, utterances, addressed personas, quest/objective projections, narrative state, attention, participant attribution, and conversation lifecycle.

Any cloud, local, or embedded story/narrative engine can implement that profile through an adapter. Runtime clients must not need provider-specific types.

A non-binding vocabulary draft lives in `docs/NARRATIVE-RUNTIME-PROFILE-DRAFT.md` so independent providers can align session, participant, perception, utterance, and idempotency semantics before the normative schemas are ratified.

The Narrative Runtime Profile remains a post-core-alpha normative milestone in `roadmap/STATE.md` so its schemas are built on stable core envelopes/actions rather than creating a second wire system.

## 15. Platform neutrality

Canonical DASP schemas MUST NOT expose Unreal, Unity, visionOS/RealityKit, Android XR, Meta Quest/OpenXR, media-tool, private story-engine/provider, or robot-SDK implementation types.

A platform adapter maps neutral concepts to native concepts locally:

```text
DASP entity             -> Unreal Actor
                        -> Unity GameObject
                        -> RealityKit Entity
                        -> XR/platform object

DASP character.lookAt   -> GameplayAbility/StateTree task
                        -> Unity behaviour
                        -> RealityKit animation/transform operation
                        -> robot driver command
```

DASP also MUST NOT assume the experience occurs inside a physical room. `space`, `zone`, `participant`, `entity`, and `embodiment` can represent a projection installation, AR/passthrough experience, immersive VR world, flatscreen game, robot-only system, or simulator.

See `docs/PLATFORM-NEUTRALITY.md` for the binding acceptance test.

## 16. OpenUSD

OpenUSD may describe authored spatial nouns: rooms, zones, sensors, projection surfaces, devices, anchors, and stable `dasp:entityId` metadata. DASP describes runtime verbs and facts.

USD is not a runtime action bus and must not become the gameplay/state database.

## 17. Initial transport profile

Recommended WebSocket subprotocol:

```text
dasp.v0.1.json
```

Each text frame contains one complete JSON envelope.

Recommended endpoints for a router implementation:

```text
GET /health
GET /ready
WS  /dasp
```

Transport authentication is implementation/deployment policy. The authenticated identity must agree with the envelope `source`.

## 18. Conformance strategy

JSON Schema is normative. The repository maintains language-neutral valid/invalid fixtures. Every SDK must run the same fixtures.

A tiny correct SDK is preferred to an elaborate generator that produces subtly incompatible models.

v0.1 alpha acceptance requires at least:

1. envelope/entity/node schemas;
2. capability schemas;
3. event/intent/action/result schemas;
4. state and stream schemas;
5. at least 20 valid/invalid fixture vectors;
6. a Python reference validator/client;
7. two fake nodes in the simulator;
8. capability advertisement;
9. accepted/completed action flow;
10. duplicate action deduplication;
11. expired action rejection;
12. heartbeat timeout removing capability availability;
13. causal trace of the whole flow;
14. one Unreal test client passing the same envelope/action fixtures.

## 19. Deferred beyond v0.1

Deferred until a concrete need exists:

- binary control encoding;
- NATS/MQTT broker profiles;
- generalized state patches / CRDTs;
- automatic mDNS discovery;
- federation across installations;
- synchronized future action scheduling;
- formal Dream Awake OpenUSD schema;
- resource/blob transfer protocol;
- capability composition/planning language;
- standardized skeletal stream schema;
- generic robot navigation semantics;
- persistent visitor identity.
