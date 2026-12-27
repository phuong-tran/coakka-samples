#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../../.." && pwd)"
publish_root="${COAKKA_PUBLISH_ROOT:-${repo_root}/../coakka-publish}"
source "${repo_root}/scripts/resolve-artifact.sh"
source "${repo_root}/scripts/sample-utils.sh"
source "${repo_root}/scripts/sample-metadata.sh"

coakka_require_command cmake "Install CMake, then retry."
coakka_select_macos_sdk
coakka_require_command cc "Install a C compiler, then retry."
coakka_require_command c++ "Install a C++ compiler, then retry."
coakka_require_command tar "Install tar, then retry."

coakka_native_platform() {
  local system machine
  system="$(uname -s)"
  machine="$(uname -m)"
  case "${system}:${machine}" in
    Darwin:arm64|Darwin:aarch64) printf '%s\n' "macos-aarch64" ;;
    Linux:aarch64|Linux:arm64) printf '%s\n' "linux-aarch64" ;;
    Linux:x86_64|Linux:amd64) printf '%s\n' "linux-x86_64" ;;
    *) coakka_die "Unsupported native sample platform: ${system}/${machine}" ;;
  esac
}

tmp_dir="$(coakka_sample_temp_dir)"
trap 'rm -rf "${tmp_dir}"' EXIT
platform="$(coakka_native_platform)"
IFS='|' read -r runtime_version artifact_rel expected_sha <<<"$(
  coakka_runtime_native_package_fields "${platform}"
)"
if [[ -n "${expected_sha}" ]]; then
  package_path="$(coakka_resolve_pinned_artifact \
    "${publish_root}" \
    "${artifact_rel}" \
    "${tmp_dir}/artifacts/coakka-runtime-native-v2-${runtime_version}.tar.gz" \
    "${expected_sha}")"
else
  package_path="$(coakka_resolve_artifact \
    "${publish_root}" \
    "${artifact_rel}" \
    "${tmp_dir}/artifacts/coakka-runtime-native-v2-${runtime_version}.tar.gz")"
fi
mkdir -p "${tmp_dir}/package"
tar -C "${tmp_dir}/package" -xzf "${package_path}"

package_root="${tmp_dir}/package/coakka-runtime-native-v2-${runtime_version}"
build_dir="${tmp_dir}/build"
cmake -S "${script_dir}" -B "${build_dir}" -DCMAKE_PREFIX_PATH="${package_root}" >/dev/null
cmake --build "${build_dir}" >/dev/null

case "$(uname -s)" in
  Darwin)
    DYLD_LIBRARY_PATH="${package_root}/native/${platform}" "${build_dir}/coakka_runtime_v2_native_c_basic"
    DYLD_LIBRARY_PATH="${package_root}/native/${platform}" "${build_dir}/coakka_runtime_v2_native_cpp_basic"
    ;;
  Linux)
    LD_LIBRARY_PATH="${package_root}/native/${platform}" "${build_dir}/coakka_runtime_v2_native_c_basic"
    LD_LIBRARY_PATH="${package_root}/native/${platform}" "${build_dir}/coakka_runtime_v2_native_cpp_basic"
    ;;
esac
