#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
# shellcheck source=../../../scripts/sample-utils.sh
source ../../../scripts/sample-utils.sh
coakka_prepare_go
exec go run -mod=readonly .
