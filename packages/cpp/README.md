# DASP C++ / Unreal validation boundary

This package pins the v0.1 C++ strategy and proves the canonical fixtures with a
Draft 2020-12 validator. It intentionally separates three layers:

1. `Model.hpp` contains portable C++20 value types with no engine or JSON-library types.
2. `Validation.hpp` is the UTF-8 validation boundary exposed to an engine adapter.
3. `JsonconsValidator.hpp` is a replaceable private adapter used by conformance tooling.

The adapter pins [jsoncons v1.9.0](https://github.com/danielaparker/jsoncons)
by exact commit because its jsonschema extension implements Draft 2020-12,
external `$ref` resolution, and opt-in format assertions. The dependency remains
behind `ITextMessageValidator`; it must not leak into public Unreal module
headers or DASP data types.

## Windows verification

Install Visual Studio 2022 with Desktop development with C++ and CMake, then run:

```powershell
cd packages/cpp
powershell -ExecutionPolicy Bypass -File scripts/verify-windows.ps1
```

The CMake build fetches the pinned jsoncons tag, compiles with C++20, and runs all
shared valid/invalid fixtures.

## Unreal integration strategy

- Parse transport text with Unreal's [`Json` module](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Json?lang=en-US) (`FJsonObject`/`FJsonValue`).
- Validate the untouched UTF-8 document before mapping it into USTRUCTs or acting on it.
- Put jsoncons in a private third-party validation module; if that module enables
  C++ exceptions, catch every exception inside the module boundary.
- Return only `ValidationResult` across the public boundary.
- Convert `std::string`/SI transforms to `FString`, `FVector`, and `FQuat` in the
  Unreal adapter. Perform handedness/axis/unit conversion exactly once there.
- Keep wire payloads generic until their `kind` schema passes. Decode only the
  payload type needed by the receiving subsystem.
- Run the shared fixture executable in CI and an Unreal Automation smoke test on
  Windows. Never treat successful JSON parsing as schema validation.

The portable model is compile-checked on Linux. UE 5.8.1 compilation and module
descriptor verification must run on the Windows Unreal installation.
