#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../../.." && pwd)"
source "${repo_root}/scripts/sample-utils.sh"

coakka_require_command dotnet "Install the .NET 8 runtime and SDK 8 or newer, then retry."

tmp_dir="$(coakka_sample_temp_dir)"
trap 'rm -rf "${tmp_dir}"' EXIT
export NUGET_PACKAGES="${tmp_dir}/nuget-packages"
export NUGET_HTTP_CACHE_PATH="${tmp_dir}/http-cache"

dotnet new console -o "${tmp_dir}/consumer" --framework net8.0 --force >/dev/null
dotnet add "${tmp_dir}/consumer/consumer.csproj" package CoAkka.Logger \
  --version 1.2.3 \
  --source "https://api.nuget.org/v3/index.json" >/dev/null
cp "${script_dir}/Program.cs" "${tmp_dir}/consumer/Program.cs"

dotnet run --project "${tmp_dir}/consumer/consumer.csproj"
