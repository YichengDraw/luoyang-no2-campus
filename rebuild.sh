#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source ./env
if ! command -v node >/dev/null; then
    printf '%s\n' "需要 Node.js 22。装好后回到本文件所在目录执行 node rebuild.cjs。" >&2
    exit 1
fi
unset NODE_PATH NODE_OPTIONS
exec node --no-global-search-paths rebuild.cjs "$@"
