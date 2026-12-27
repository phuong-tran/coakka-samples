#!/usr/bin/env bash
# Variables are the sourced manifest API consumed by repository/product callers.
# shellcheck disable=SC2034

COAKKA_RUNTIME_PYTHON_VERSION="3.4.1"
COAKKA_RUNTIME_NATIVE_VERSION="3.4"
COAKKA_RUNTIME_NATIVE_RELEASE="3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8"
COAKKA_RUNTIME_NATIVE_ARTIFACT="coakka-runtime/native/releases/${COAKKA_RUNTIME_NATIVE_RELEASE}/coakka-runtime-native-v2-${COAKKA_RUNTIME_NATIVE_VERSION}.tar.gz"
COAKKA_RUNTIME_NATIVE_SHA256="79e06520d250fb234ee3d8dc6413b65d10649dddf54840b55e13045a15395d0a"
COAKKA_RUNTIME_ADDON_NATIVE_ARTIFACT="runtime/native/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-runtime-native-v2-2.5.1.tar.gz"

COAKKA_RUNTIME_SAMPLE_ROWS=(
  "runtime|swift|registry-basic|Use CoAkka Runtime 3.4.1 from SwiftPM for a request and reply"
  "runtime|bun|registry-basic|Run a local request and reply in Bun using bun.lock"
  "runtime|node|registry-basic|Run a local request and reply in Node.js using package-lock.json"
  "runtime|python|registry-basic|Use coakka-runtime-python ${COAKKA_RUNTIME_PYTHON_VERSION} from PyPI in a temporary environment"
  "runtime|electron|registry-basic|Desktop session. Send a request from the window through the main process"
  "runtime|csharp|registry-basic|Use CoAkka.Runtime 3.4.1 from NuGet for a C# request and reply"
  "runtime|go|registry-basic|Use the public Go module v3.4.1 for a request and reply"
  "runtime|rust|registry-basic|Use crates.io for a Rust request and reply"
  "runtime|tauri|registry-basic|Use crates.io for a Tauri command without a window"
  "runtime|jvm|registry-basic|Maven Central request and reply. Use coakka-runtime kotlin or coakka-runtime java"
  "runtime|jvm|basic|Private JVM candidate. Run one local request and reply from Kotlin"
  "runtime|jvm|java-basic|Private JVM candidate. Run one local request and reply from Java"
  "runtime|jvm|deadletter|Private JVM candidate. Verify a matched deadletter from Kotlin"
  "runtime|jvm|java-deadletter|Private JVM candidate. Observe a deadletter from Java"
  "runtime|python|basic|Run one local request/reply echo from Python"
  "runtime|python|deadletter|Verify a missing Python route returns a matched deadletter"
  "runtime|python|hot-reload|Apply route snapshots and reject stale/invalid generations from Python"
  "runtime|node|basic|Private Node.js candidate. Run one local request and reply"
  "runtime|node|deadletter|Private Node.js candidate. Check a missing route and matched deadletter"
  "runtime|bun|basic|Private Bun candidate. Run one local request and reply"
  "runtime|tauri|intent-command|Legacy 3.3.2 archive. Run one intent through the Tauri-shaped Rust command bridge"
  "runtime|tauri|desktop-intent|Legacy 3.3.2 archive. Run the Tauri desktop intent app host smoke"
  "runtime|electron|basic|Private Electron candidate. Run a renderer intent through the main process"
  "runtime|go|basic|Private Go candidate. Run one local request and reply"
  "runtime|go|deadletter|Private Go candidate. Check a missing route and matched deadletter"
  "runtime|go|replica-file-fanout|Private Go candidate. Send a file to replicas"
  "runtime|csharp|basic|Verify a private C# candidate from a local feed"
  "runtime|rust|basic|Legacy 3.3.2 archive. Run one local request/reply echo from Rust"
  "runtime|swift|basic|Private Swift candidate. Run one local request and reply"
  "runtime|zig|basic|Run one native runtime lifecycle, raw request/reply, and route-miss check from Zig"
  "runtime|mojo|basic|Run one native runtime lifecycle, raw request/reply, and route-miss check from Mojo"
  "runtime|native|basic|Run one route snapshot and route-miss diagnostic from C and C++"
  "runtime|native|pressure|Show bounded runtime queue pressure and deadletter counters from C"
)

COAKKA_SCENARIO_ROWS=(
  "customer-crud|spring-boot-single-process|Spring Boot web UI plus local runtime store target"
  "customer-crud|spring-boot-starter-local|Spring Boot starter sample with local @CoAkkaHandler targets"
  "customer-crud|quarkus-local|Quarkus Kotlin web UI plus local runtime store target"
  "customer-crud|kotlin-desktop-local|Kotlin Swing desktop UI plus local runtime store target"
  "customer-crud|python-desktop-local|Python Tk desktop UI plus local runtime store target"
  "customer-crud|spring-boot-spring-boot|Spring Boot web UI plus Spring Boot customer store"
  "customer-crud|spring-boot-node|Spring Boot web UI plus Node.js customer store"
  "customer-crud|spring-boot-go|Spring Boot web UI plus Go customer store"
  "customer-crud|spring-boot-csharp|Spring Boot web UI plus C# customer store"
  "customer-crud|spring-boot-nodes|Spring Boot web UI plus Node.js store and audit services"
)

COAKKA_CONTAINER_ROWS=(
  "node-python|Node.js web container to Python store container"
)

COAKKA_ADDON_ROWS=(
  "https|HTTPS object"
  "s3|S3 or MinIO GetObject"
  "local-drop|Anchored POSIX local drop"
  "azure-blob|Version-pinned Azure Blob SAS object"
  "gcs|Generation-pinned GCS signed object"
  "webdav|Strong-ETag WebDAV resource"
  "oci-registry|Content-addressed OCI registry blob"
  "huggingface-hub|Commit-pinned Hugging Face Hub file"
  "github-release|Identity-pinned GitHub release asset"
  "google-drive|Retained Google Drive blob revision"
  "dropbox|Immutable Dropbox file revision"
  "sftp|Host-key-pinned SFTP file"
)

COAKKA_RUNTIME_ARTIFACT_ROWS=(
  "CoAkka Runtime Core 3.4 Native SDK|${COAKKA_RUNTIME_NATIVE_ARTIFACT}"
  # The historical Publish inventory also covers the addon compatibility SDK.
  "runtime Native package|${COAKKA_RUNTIME_ADDON_NATIVE_ARTIFACT}"
  "runtime addon HTTPS native|runtime-addons/artifact-publisher-https/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-https-native-1.1.0.tar.gz"
  "runtime addon S3 native|runtime-addons/artifact-publisher-s3/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-s3-native-1.1.0.tar.gz"
  "runtime addon Local Drop native|runtime-addons/artifact-publisher-local-drop/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-local-drop-native-1.1.0.tar.gz"
  "runtime addon Azure Blob native|runtime-addons/artifact-publisher-azure-blob/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-azure-blob-native-1.1.0.tar.gz"
  "runtime addon GCS native|runtime-addons/artifact-publisher-gcs/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-gcs-native-1.1.0.tar.gz"
  "runtime addon WebDAV native|runtime-addons/artifact-publisher-webdav/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-webdav-native-1.1.0.tar.gz"
  "runtime addon OCI Distribution native|runtime-addons/artifact-publisher-oci-registry/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-oci-registry-native-1.1.0.tar.gz"
  "runtime addon Hugging Face Hub native|runtime-addons/artifact-publisher-huggingface-hub/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-huggingface-hub-native-1.1.0.tar.gz"
  "runtime addon GitHub Release native|runtime-addons/artifact-publisher-github-release/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-github-release-native-1.1.0.tar.gz"
  "runtime addon Google Drive native|runtime-addons/artifact-publisher-google-drive/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-google-drive-native-1.1.0.tar.gz"
  "runtime addon Dropbox native|runtime-addons/artifact-publisher-dropbox/native/releases/1.1.0+d1032f6d/coakka-runtime-addon-artifact-publisher-dropbox-native-1.1.0.tar.gz"
  "runtime addon SFTP native|runtime-addons/artifact-publisher-sftp/native/releases/1.2.0+88b9a047/coakka-runtime-addon-artifact-publisher-sftp-native-1.2.0.tar.gz"
  "runtime JVM jar|runtime/jvm/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-jvm-native-runtime-v2-2.5.3-g26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e.jar"
  "runtime Python wheel|runtime/python/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka_v2_connector-2.5.3-py3-none-any.whl"
  "runtime Node package|runtime/node/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-v2-connector-node-2.5.3.tgz"
  "runtime Bun package|runtime/bun/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-v2-connector-bun-2.5.3.tgz"
  "runtime Electron package|runtime/electron/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-v2-connector-electron-2.5.3.tgz"
  "runtime Go package|runtime/go/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-v2-connector-go-2.5.3.tar.gz"
  "runtime C# package|runtime/csharp/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/CoAkka.Runtime.2.5.3.nupkg"
  "runtime Rust package|runtime/rust/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-runtime-rs-2.5.3.tar.gz"
  "runtime Swift package|runtime/swift/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-runtime-swift-2.5.3.tar.gz"
  "runtime Mojo source package|runtime/mojo/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-runtime-mojo-2.5.3-source.tar.gz"
  "runtime Zig source package|runtime/zig/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-runtime-zig-2.5.3-source.tar.gz"
  "runtime Tauri source package|runtime/tauri/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/coakka-runtime-tauri-intents-2.5.3-source.tar.gz"
  "Spring Boot starter Maven jar|maven/io/github/phuong-tran/coakka/spring-boot-starter/2.5.3/spring-boot-starter-2.5.3.jar"
  "Quarkus extension Maven jar|maven/io/github/phuong-tran/coakka/quarkus-extension/2.5.3/quarkus-extension-2.5.3.jar"
  "coakka-client linux-x86_64 2.5.1|coakka-tools/coakka-client/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-client-v2-2.5.1-linux-x86_64.tar.gz"
  "coakka-client linux-aarch64 2.5.1|coakka-tools/coakka-client/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-client-v2-2.5.1-linux-aarch64.tar.gz"
  "coakka-client macos-aarch64 2.5.1|coakka-tools/coakka-client/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-client-v2-2.5.1-macos-aarch64.tar.gz"
  "coakka-client windows-x86_64 2.5.1|coakka-tools/coakka-client/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-client-v2-2.5.1-windows-x86_64.tar.gz"
  "coakka-client windows-aarch64 2.5.1|coakka-tools/coakka-client/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-client-v2-2.5.1-windows-aarch64.tar.gz"
  "coakka-client docker-demo linux-x86_64 2.5.1|coakka-tools/coakka-client/docker-demo/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-client-docker-demo-v2-2.5.1-linux-x86_64.tar.gz"
  "coakka-client docker-demo linux-aarch64 2.5.1|coakka-tools/coakka-client/docker-demo/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-client-docker-demo-v2-2.5.1-linux-aarch64.tar.gz"
  "coakka-runtime-inspect linux-aarch64 2.5.1|coakka-tools/coakka-runtime-inspect/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-runtime-inspect-v2-2.5.1-linux-aarch64.tar.gz"
  "coakka-runtime-inspect linux-x86_64 2.5.1|coakka-tools/coakka-runtime-inspect/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-runtime-inspect-v2-2.5.1-linux-x86_64.tar.gz"
  "coakka-runtime-inspect macos-aarch64 2.5.1|coakka-tools/coakka-runtime-inspect/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-runtime-inspect-v2-2.5.1-macos-aarch64.tar.gz"
  "coakka-runtime-inspect windows-x86_64 2.5.1|coakka-tools/coakka-runtime-inspect/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-runtime-inspect-v2-2.5.1-windows-x86_64.tar.gz"
  "coakka-runtime-inspect windows-aarch64 2.5.1|coakka-tools/coakka-runtime-inspect/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-runtime-inspect-v2-2.5.1-windows-aarch64.tar.gz"
)

COAKKA_RUNTIME_TOOLS_VERSION="3.3.1"
COAKKA_RUNTIME_TOOLS_RELEASE="3.3.1+16bdd692faf918d1a959c073ad20318392659f4b"
coakka_runtime_download_catalog="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../artifacts/runtime-public-downloads.tsv"

coakka_runtime_public_archive_fields() {
  awk -F '\t' -v product="$1" -v target="$2" '
    $1 == product && $2 == target && NF == 4 {
      path = $3
      sha256 = $4
      matches++
    }
    END {
      if (matches != 1 || length(sha256) != 64 || sha256 !~ /^[0-9a-f]+$/) exit 1
      print path "|" sha256
    }
  ' "${coakka_runtime_download_catalog}"
}

coakka_runtime_native_package_fields() {
  if [[ "$#" -lt 1 || "$#" -gt 2 ]]; then
    printf 'usage: coakka_runtime_native_package_fields <platform> [addon]\n' >&2
    return 2
  fi

  case "$1" in
    macos-aarch64|linux-aarch64|linux-x86_64)
      case "${2:-}" in
        addon)
          # Existing addon archives were qualified with this compatibility SDK.
          printf '%s|%s|\n' '2.5.1' \
            "${COAKKA_RUNTIME_ADDON_NATIVE_ARTIFACT}" ;;
        '')
          printf '%s|%s|%s\n' "${COAKKA_RUNTIME_NATIVE_VERSION}" \
            "${COAKKA_RUNTIME_NATIVE_ARTIFACT}" "${COAKKA_RUNTIME_NATIVE_SHA256}" ;;
        *) printf 'unsupported native runtime package consumer: %s\n' "$2" >&2; return 1 ;;
      esac
      ;;
    *)
      printf 'unsupported native runtime package platform: %s\n' "$1" >&2
      return 1
      ;;
  esac
}
