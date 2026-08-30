$ErrorActionPreference = "Stop"
$PackageRoot = Split-Path -Parent $PSScriptRoot

Push-Location $PackageRoot
try {
  cmake --preset windows-msvc
  cmake --build --preset windows-msvc-release
  ctest --preset windows-msvc-release
} finally {
  Pop-Location
}
