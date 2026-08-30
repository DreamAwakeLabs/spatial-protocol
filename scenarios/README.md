# DASP semantic scenarios

Scenarios describe behavior that standard JSON Schema cannot express. They are
language-neutral inputs for reference clients, routers, executors, and SDK test
suites.

`action-idempotency-ttl.v0.1.json` establishes four rules:

1. a fresh, unexpired action may execute;
2. a known duplicate is deduplicated even if its original TTL has since elapsed;
3. reusing an `actionId` for different semantics is rejected as
   `idempotencyConflict`;
4. a never-seen expired action is rejected as `expired` before side effects.

Scenario-relative request paths are resolved from the scenario directory.

`transform-normalization.v0.1.json` proves that component bounds alone are not
enough: rotation quaternions must also have unit length within the declared
tolerance.
