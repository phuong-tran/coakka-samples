#!/usr/bin/env bash
set -euo pipefail

# Start at the checkout root so the private candidate's global.json does not select the SDK.
cd "$(dirname "${BASH_SOURCE[0]}")/../../.."
exec dotnet run --project coakka-runtime/csharp/registry-basic/CoAkkaRuntimeFirstRun.csproj
