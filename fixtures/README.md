# DASP conformance fixtures

`manifest.json` is the language-neutral index for executable conformance cases.
Each entry names:

- a unique case name;
- a schema filename from `schemas/`;
- an instance path relative to this directory;
- whether that instance must pass or fail validation.

Files under `valid/` and `invalid/` are plain JSON values. A fixture can target
an envelope or a standalone identifier/payload schema; directory placement alone
does not select its schema. Every fixture must appear exactly once in the
manifest.

SDKs and conformance harnesses should consume this manifest rather than copying
the cases into language-specific tests. Payload fixtures added by later roadmap
rows will use the same mechanism.
