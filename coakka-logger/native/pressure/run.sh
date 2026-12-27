#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../../.." && pwd)"
publish_root="${COAKKA_PUBLISH_ROOT:-${repo_root}/../coakka-publish}"
source "${repo_root}/scripts/resolve-artifact.sh"
source "${repo_root}/scripts/sample-utils.sh"

if [[ "$#" -gt 1 || ("$#" == 1 && "$1" != c && "$1" != cpp) ]]; then
  coakka_die "Usage: $0 [c|cpp]"
fi
languages=(c cpp)
if [[ "$#" == 1 ]]; then
  languages=("$1")
fi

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
    Darwin:arm64 | Darwin:aarch64) printf '%s\n' "macos-aarch64" ;;
    Linux:aarch64 | Linux:arm64) printf '%s\n' "linux-aarch64" ;;
    Linux:x86_64 | Linux:amd64) printf '%s\n' "linux-x86_64" ;;
    *) coakka_die "Unsupported native sample platform: ${system}/${machine}" ;;
  esac
}

tmp_dir="$(coakka_sample_temp_dir)"
trap 'rm -rf "${tmp_dir}"' EXIT
artifact_rel="logger/native/releases/1.2.1+f50756ebff0d/coakka-logger-native-1.2.1.tar.gz"
package_path="$(coakka_resolve_artifact "${publish_root}" "${artifact_rel}" "${tmp_dir}/artifacts/coakka-logger-native-1.2.1.tar.gz")"
mkdir -p "${tmp_dir}/package"
tar -C "${tmp_dir}/package" -xzf "${package_path}"

package_root="${tmp_dir}/package/coakka-logger-native-1.2.1"
platform="$(coakka_native_platform)"
build_dir="${tmp_dir}/build"
cmake -S "${script_dir}" -B "${build_dir}" -DCMAKE_PREFIX_PATH="${package_root}" >/dev/null
for language in "${languages[@]}"; do
  target="coakka_logger_native_${language}_pressure"
  cmake --build "${build_dir}" --target "$target" >/dev/null
  case "$(uname -s)" in
    Darwin) DYLD_LIBRARY_PATH="$package_root/native/$platform" "$build_dir/$target" ;;
    Linux) LD_LIBRARY_PATH="$package_root/native/$platform" "$build_dir/$target" ;;
  esac
done
