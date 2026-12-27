#!/usr/bin/env bash

coakka_die() {
  echo "[coakka-samples] $*" >&2
  exit 1
}

coakka_note() {
  echo "[coakka-samples] $*" >&2
}

coakka_sample_temp_dir() {
  # macOS mktemp without a template can ignore the caller's TMPDIR.
  local parent
  parent="$(CDPATH='' cd -P -- "${TMPDIR:-/tmp}" && pwd)" || return 1
  mktemp -d "${parent}/coakka-sample.XXXXXX"
}

coakka_require_command() {
  if [[ "$#" -lt 2 ]]; then
    coakka_die "usage: coakka_require_command <command> <install-hint>"
  fi

  local command_name="$1"
  local install_hint="$2"
  if ! command -v "${command_name}" >/dev/null 2>&1; then
    coakka_die "Missing required command '${command_name}'. ${install_hint}"
  fi
}

coakka_require_file() {
  if [[ "$#" -lt 2 ]]; then
    coakka_die "usage: coakka_require_file <path> <hint>"
  fi

  local file_path="$1"
  local hint="$2"
  if [[ ! -f "${file_path}" ]]; then
    coakka_die "Missing required file '${file_path}'. ${hint}"
  fi
}

coakka_require_executable_file() {
  if [[ "$#" -lt 2 ]]; then
    coakka_die "usage: coakka_require_executable_file <path> <hint>"
  fi

  local file_path="$1"
  local hint="$2"
  if [[ ! -x "${file_path}" ]]; then
    coakka_die "Missing executable file '${file_path}'. ${hint}"
  fi
}

# Go calls the same target arm64 or amd64 across hosts. The published
# SDK archive and Logger module share the platform directory names below.
coakka_go_target() {
  case "$1" in
    darwin/arm64) echo macos-aarch64 ;;
    linux/amd64) echo linux-x86_64 ;;
    linux/arm64) echo linux-aarch64 ;;
    windows/amd64) echo windows-x86_64 ;;
    windows/arm64) echo windows-aarch64 ;;
    *) coakka_die "No matching release for $1." ;;
  esac
}

coakka_select_macos_sdk() {
  # A separately installed Command Line Tools SDK can be newer than the active linker.
  if [[ "$(uname -s)" == Darwin && -z "${SDKROOT:-}" ]] && command -v xcrun >/dev/null; then
    SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
    export SDKROOT
  fi
}

coakka_prepare_go() {
  coakka_require_command go "Install Go and a C compiler for your platform, then retry."
  # Use the sample's module even when the checkout sits inside another Go workspace.
  export GOWORK=off CGO_ENABLED=1
  coakka_select_macos_sdk
}

coakka_python_bin() {
  printf '%s\n' "${COAKKA_PYTHON:-python3}"
}

coakka_require_python_venv() {
  local python_bin
  python_bin="$(coakka_python_bin)"
  coakka_require_command "${python_bin}" "Install Python 3.11 or newer, then retry."
  "${python_bin}" -m venv --help >/dev/null 2>&1 ||
    coakka_die "Python venv support is required. Install the venv module for ${python_bin}, then retry."
}

coakka_with_python_wheel_env() {
  if [[ "$#" -lt 2 ]]; then
    coakka_die "usage: coakka_with_python_wheel_env <wheel-path> <script> [args...]"
  fi

  local wheel_path="$1"
  shift

  coakka_require_python_venv
  local python_bin tmp_dir venv_python status cleanup
  python_bin="$(coakka_python_bin)"
  tmp_dir="$(coakka_sample_temp_dir)"
  printf -v cleanup 'rm -rf -- %q' "${tmp_dir}"
  # Capture the shell-quoted path before Bash releases the function locals.
  trap -- "${cleanup}" EXIT INT TERM
  "${python_bin}" -m venv "${tmp_dir}/venv"
  venv_python="${tmp_dir}/venv/bin/python"
  PIP_DISABLE_PIP_VERSION_CHECK=1 "${venv_python}" -m pip install "${wheel_path}" >/dev/null

  set +e
  "${venv_python}" "$@"
  status="$?"
  set -e

  rm -rf "${tmp_dir}"
  trap - EXIT INT TERM
  return "${status}"
}

coakka_with_python_package_env() {
  if [[ "$#" -lt 2 ]]; then
    coakka_die "usage: coakka_with_python_package_env <package-spec> <script> [args...]"
  fi

  local package_spec="$1"
  shift

  coakka_require_python_venv
  local python_bin tmp_dir venv_python status cleanup
  python_bin="$(coakka_python_bin)"
  tmp_dir="$(coakka_sample_temp_dir)"
  printf -v cleanup 'rm -rf -- %q' "${tmp_dir}"
  # Capture the shell-quoted path before Bash releases the function locals.
  trap -- "${cleanup}" EXIT INT TERM
  "${python_bin}" -m venv "${tmp_dir}/venv"
  venv_python="${tmp_dir}/venv/bin/python"
  PIP_DISABLE_PIP_VERSION_CHECK=1 "${venv_python}" -m pip install --no-cache-dir "${package_spec}" >/dev/null

  set +e
  "${venv_python}" "$@"
  status="$?"
  set -e

  rm -rf "${tmp_dir}"
  trap - EXIT INT TERM
  return "${status}"
}

coakka_launch_customer() {
  local python_bin
  python_bin="$(coakka_python_bin)"
  coakka_require_command "${python_bin}" "Install Python 3 to supervise the customer sample."
  exec "${python_bin}" -I -B "$(dirname "${BASH_SOURCE[0]}")/customer-launcher.py" "$@"
}

coakka_customer_stop_help() {
  coakka_note "No background process is managed by this command. Press Ctrl+C in each launching terminal."
}
