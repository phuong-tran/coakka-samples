#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[runtime/run-all] Kotlin registry-basic"
bash "${script_dir}/jvm/registry-basic/run.sh" kotlin

echo "[runtime/run-all] Java registry-basic"
bash "${script_dir}/jvm/registry-basic/run.sh" java

echo "[runtime/run-all] Python basic"
bash "${script_dir}/python/basic/run.sh"

echo "[runtime/run-all] Python deadletter"
bash "${script_dir}/python/deadletter/run.sh"

echo "[runtime/run-all] Python hot reload"
bash "${script_dir}/python/hot-reload/run.sh"

echo "[runtime/run-all] Node basic"
bash "${script_dir}/node/basic/run.sh"

echo "[runtime/run-all] Node deadletter"
bash "${script_dir}/node/deadletter/run.sh"

echo "[runtime/run-all] Go basic"
bash "${script_dir}/go/basic/run.sh"

echo "[runtime/run-all] Go deadletter"
bash "${script_dir}/go/deadletter/run.sh"

echo "[runtime/run-all] C# registry-basic"
bash "${script_dir}/csharp/registry-basic/run.sh"

echo "[runtime/run-all] Rust basic"
bash "${script_dir}/rust/basic/run.sh"

echo "[runtime/run-all] Zig basic"
bash "${script_dir}/zig/basic/run.sh"

echo "[runtime/run-all] Mojo basic"
bash "${script_dir}/mojo/basic/run.sh"

echo "[runtime/run-all] Native C/C++ basic"
bash "${script_dir}/native/basic/run.sh"

echo "[runtime/run-all] Native C pressure"
bash "${script_dir}/native/pressure/run.sh"
