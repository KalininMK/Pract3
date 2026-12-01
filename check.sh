#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")"
export PYTHONUTF8=1
export PYTHONDONTWRITEBYTECODE=1
if command -v py >/dev/null 2>&1 && py -3 -V >/dev/null 2>&1; then
    exec py -3 check.py
fi
for interpreter in python3 python; do
    if "$interpreter" -c 'import sys; sys.exit(sys.version_info < (3, 8))' >/dev/null 2>&1; then
        exec "$interpreter" check.py
    fi
done
echo 'Для проверки установите Python 3.8 или новее.' >&2
exit 1
