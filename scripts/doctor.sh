#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/.." && pwd)"
source "${script_dir}/sample-metadata.sh"

missing_count=0

print_version() {
  case "$1" in
    cargo|rustc|bun)
      "$1" --version
      ;;
    swift)
      swift --version 2>&1 | sed -n '1p'
      ;;
    java)
      java -version 2>&1 | head -n 1
      ;;
    python3)
      python3 --version 2>&1 | head -n 1
      ;;
    node)
      node --version 2>&1 | head -n 1
      ;;
    npm)
      npm --version 2>&1 | head -n 1 | sed 's/^/npm /'
      ;;
    go)
      go version 2>&1 | head -n 1
      ;;
    dotnet)
      dotnet --version 2>&1 | head -n 1 | sed 's/^/.NET SDK /'
      ;;
    zig)
      zig version 2>&1 | head -n 1 | sed 's/^/Zig /'
      ;;
    mojo)
      mojo --version 2>&1 | head -n 1
      ;;
    curl)
      curl --version 2>&1 | head -n 1
      ;;
    tar)
      printf 'tar at %s\n' "$(command -v tar)"
      ;;
    cmake)
      cmake --version 2>&1 | head -n 1
      ;;
    *)
      printf '%s at %s\n' "$1" "$(command -v "$1")"
      ;;
  esac
}

check_command() {
  local command_name="$1"
  local affects="$2"
  local hint="$3"

  if command -v "${command_name}" >/dev/null 2>&1; then
    printf '[ok]      %-8s %s\n' "${command_name}" "$(print_version "${command_name}")"
  else
    printf '[missing] %-8s affects %s. %s\n' "${command_name}" "${affects}" "${hint}"
    missing_count=$((missing_count + 1))
  fi
}

command_version_fields() {
  case "$1" in
    java)
      java -version 2>&1 | sed -n '1s/.*version "\([0-9][0-9]*\).*/\1 0/p'
      ;;
    python3)
      python3 -c 'import sys; print(sys.version_info.major, sys.version_info.minor)'
      ;;
    node)
      node -p 'process.versions.node.split(".").slice(0, 2).join(" ")'
      ;;
    go)
      go version | sed -En 's/.* go([0-9]+)\.([0-9]+)(\.([0-9]+))?.*/\1 \2 \4/p'
      ;;
    dotnet)
      dotnet --version | sed -n 's/^\([0-9][0-9]*\)\.\([0-9][0-9]*\).*/\1 \2/p'
      ;;
    zig)
      zig version | sed -n 's/^\([0-9][0-9]*\)\.\([0-9][0-9]*\).*/\1 \2/p'
      ;;
    mojo)
      mojo --version | sed -n 's/^Mojo \([0-9][0-9]*\)\.\([0-9][0-9]*\).*/\1 \2/p'
      ;;
  esac
}

check_minimum_version() {
  local command_name="$1"
  local label="$2"
  local min_major="$3"
  local min_minor="$4"
  local min_patch="${5:-0}"
  local version major minor patch

  if ! command -v "${command_name}" >/dev/null 2>&1; then
    return 0
  fi

  version="$(command_version_fields "${command_name}")"
  if [[ -z "${version}" ]]; then
    printf '[warn]    %-8s could not parse version for %s\n' "${command_name}" "${label}"
    return 0
  fi

  read -r major minor patch <<<"${version}"
  if (( major < min_major || (major == min_major && minor < min_minor) ||
        (major == min_major && minor == min_minor && patch < min_patch) )); then
    printf '[warn]    %-8s %s expect %s.%s%s or newer\n' "${command_name}" "${label}" "${min_major}" "${min_minor}" "${5:+.$5}"
  fi
}

# The historical warehouse manifest is checked independently. Archive
# examples use their own release pins, while Cargo resolves new projects.
archive_sample_path() {
  local language="$1"
  python3 - "${repo_root}" "${language}" <<'PYTHON'
import json
import sys
from pathlib import Path

root, language = sys.argv[1:]
pin = Path(root) / "coakka-runtime" / "artifacts" / f"runtime-{language}-candidate.json"
record = json.loads(pin.read_text(encoding="utf-8"))
version = record["version"] if language == "rust" else record["aggregateVersion"]
release = f"{version}+{record['coreCommit']}"
print(f"coakka-runtime/{language}/releases/{release}/{record['archive']['file']}")
PYTHON
}

print_artifact_source() {
  local publish_root raw_base row label language relative_path missing_artifacts first_artifact verify_script
  publish_root="$(coakka_default_publish_root "${repo_root}")"
  raw_base="${COAKKA_PUBLISH_RAW_BASE:-${COAKKA_PUBLISH_RAW_BASE_DEFAULT}}"
  missing_artifacts=0
  first_artifact=""
  verify_script="${publish_root}/scripts/verify-public-surface.sh"

  printf '\nArtifact source:\n'
  printf '  local publish root: %s\n' "${publish_root}"

  if [[ -d "${publish_root}" ]]; then
    printf '  [ok] local public publish checkout exists\n'
    for row in "${COAKKA_ARTIFACT_ROWS[@]}"; do
      IFS='|' read -r label relative_path <<<"${row}"
      case "${relative_path}" in
        runtime/rust/releases/*|runtime/tauri/releases/*)
          if ! command -v python3 >/dev/null 2>&1; then
            printf '  [skip] %s archive check needs Python 3\n' "${label}"
            continue
          fi
          language="${relative_path#runtime/}"
          relative_path="$(archive_sample_path "${language%%/*}")"
          label="${label} (legacy archive)"
          ;;
      esac
      if [[ ! -f "${publish_root}/${relative_path}" ]]; then
        printf '  [missing local] %-21s %s\n' "${label}" "${relative_path}"
        missing_artifacts=$((missing_artifacts + 1))
      fi
    done

    if [[ "${missing_artifacts}" -eq 0 ]]; then
      printf '  [ok] all pinned local artifacts are present\n'
    else
      printf '  local checkout is incomplete for the published artifact set; samples can still download missing artifacts from public raw base\n'
    fi

    if [[ -x "${verify_script}" ]]; then
      if [[ "${COAKKA_PIN_CHECK_PUBLISH_GATE:-0}" != "1" ]]; then
        printf '  [skip] public publish verification gate disabled; set COAKKA_PIN_CHECK_PUBLISH_GATE=1 to enable\n'
      elif "${verify_script}" >/dev/null 2>&1; then
        printf '  [ok] public publish verification gate passes\n'
      else
        printf '  [warn] public publish verification gate failed\n'
      fi
    else
      printf '  verification gate not found in local public publish checkout\n'
    fi
  else
    printf '  local checkout not found; logger samples will download artifacts when needed\n'
  fi

  printf '  public raw base: %s\n' "${raw_base}"
  if command -v curl >/dev/null 2>&1; then
    if [[ "${COAKKA_DOCTOR_NETWORK:-0}" == "1" ]]; then
      IFS='|' read -r _ first_artifact <<<"${COAKKA_ARTIFACT_ROWS[0]}"
      if curl -fsI --max-time 10 "${raw_base%/}/${first_artifact}" >/dev/null; then
        printf '  [ok] public artifact URL is reachable\n'
      else
        printf '  [warn] public artifact URL was not reachable from this machine\n'
      fi
    else
      printf '  network check skipped; set COAKKA_DOCTOR_NETWORK=1 to test public artifact reachability\n'
    fi
  else
    printf '  [missing] curl is required when local artifacts are not present\n'
  fi
}

cat <<'EOF'
coakka-samples doctor

The default `bash run.sh` quickstart uses CPython 3.11+ with venv and installs
the published Python connector from PyPI. It needs no Docker, Node.js,
separate Core installation or private candidate package. Run `bash run.sh help`
for explicit product commands; container examples run only when selected.

Install only the toolchain for the language you want to try. Missing commands
below only affect the matching samples.

Toolchains:
EOF

check_command cargo "Rust and Tauri registry samples" "Install Rust 1.77.2 or newer with Cargo."
check_command rustc "Rust and Tauri registry samples" "Install Rust 1.77.2 or newer."
check_command java "JVM samples" "Install JDK 17 or newer."
check_command mvn "JVM protocol listeners" "Use Maven for automatic setup or follow the manual classpath instructions."
check_command python3 "Python samples" "Install Python 3.11 or newer."
check_command swift "Swift samples" "Use SwiftPM 6 or newer and the platform tools for your target."
check_command bun "Bun samples" "Use Bun 1.3.14+ for Runtime, 1.4.0+ on Windows ARM64."
check_command node "Node.js samples" "Use Node.js 22+ for Runtime and HTTP, 22.12+ for Electron."
check_command npm "Node.js samples" "Install npm."
check_command go "Go samples" "Use Go 1.18+ for Logger, 1.22.12+ for Runtime and 1.23+ for HTTP and Stock API. Runtime on Windows ARM64 needs 1.25.5+."
check_command dotnet "C# samples" "Install .NET 8 runtime and SDK 8 or newer."
check_command zig "Zig logger and runtime samples" "Install Zig 0.16 or newer."
check_command mojo "Mojo logger and runtime samples" "Install Mojo 1.0 beta or newer."
check_command cmake "native C/C++ samples" "Install CMake."
check_command cc "native C samples" "Install a C compiler."
check_command c++ "native C++ samples" "Install a C++ compiler."
check_command tar "Go and native package samples" "Install tar."
check_command curl "artifact download fallback" "Install curl or provide COAKKA_PUBLISH_ROOT."

check_minimum_version java "JVM samples" 17 0
check_minimum_version python3 "Python samples" 3 11
check_minimum_version node "Node.js Runtime and HTTP samples" 22 0
check_minimum_version go "Go logger samples" 1 18
check_minimum_version go "HTTP protocol listeners and Stock API" 1 23
if command -v go >/dev/null && [[ "$(go version)" == *windows/arm64 ]]; then
  check_minimum_version go "Runtime v3 samples on Windows ARM64" 1 25 5
else
  check_minimum_version go "Runtime v3 samples" 1 22 12
fi
check_minimum_version dotnet "C# registry samples" 8 0
check_minimum_version zig "Zig logger and runtime samples" 0 16
check_minimum_version mojo "Mojo logger and runtime samples" 1 0

print_artifact_source

cat <<'EOF'

Runtime samples:
  The root quickstart runs the current published Python registry example.
  Runtime swift, node, bun, electron and python default to registry-basic.
  For a desktop example, run Electron in a graphical session.
  For C or C++ HTTP listeners, point COAKKA_HTTP_SDK at SDK 2.5.0.
  Go samples need a C11 compiler. Runtime v3.4.1 and Logger v1.2.6 include
  their native libraries. Runtime go basic, deadletter and replica-file-fanout
  are private candidates. Choose coakka-runtime go for the public module.
  For Go HTTP v2.5.1 and the Stock API, run bash scripts/install-go-http-sdk.sh DIR
  and set COAKKA_HTTP_SDK to that SDK 2.5.0 directory.
  Cargo supplies the native libraries for the Rust and Tauri registry examples.
  The legacy Rust and Tauri archive checks apply only to those older examples.
  Other explicitly named samples retain their own versions and prerequisites;
  the artifact inventory above describes archive-backed and legacy lanes.
  Runtime JVM, Python, Node.js, Go, C#, Rust, native C/C++, Spring Boot, and
  Quarkus samples are backed by the published artifact surface. Zig and
  Mojo runtime samples use public source connector packages. Zig and Mojo
  logger samples use the public native logger archive. Both lanes require local
  Zig/Mojo toolchains.
EOF

printf '\nTry:\n'
printf '  bash run.sh\n'
printf '  bash run.sh list\n'
printf '  bash run.sh coakka-runtime swift\n'
printf '  bash run.sh coakka-logger swift pressure\n'
printf '  bash run.sh coakka-http-runtime swift\n'
printf '  bash run.sh coakka-runtime go\n'
printf '  bash run.sh coakka-logger go\n'
printf '  bash run.sh coakka-logger go pressure\n'
printf '  bash run.sh coakka-http-runtime go\n'
printf '  bash run.sh coakka-http-runtime rust\n'
printf '  bash run.sh coakka-runtime rust\n'
printf '  bash run.sh coakka-runtime tauri\n'
printf '  bash run.sh coakka-logger java\n'
printf '  bash run.sh coakka-logger kotlin\n'
printf '  bash run.sh coakka-runtime java\n'
printf '  bash run.sh coakka-runtime kotlin\n'
printf '  bash run.sh coakka-http-runtime java\n'
printf '  bash run.sh coakka-http-runtime kotlin\n'
printf '  bash run.sh runtime native basic\n'
printf '  bash run.sh logger node basic\n'

exit 0
