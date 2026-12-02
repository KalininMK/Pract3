#!/usr/bin/env bash
set -eu
project_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
export PYTHONUTF8=1
case "${1:-check}" in
    check) script=check.py ;;
    assemble) script=assembler.py ;;
    interpret) script=interpreter.py ;;
    *) echo 'Использование: bash run.sh [check|assemble|interpret] [аргументы]' >&2; exit 2 ;;
esac
if [ "$#" -gt 0 ]; then shift; fi
if command -v py >/dev/null 2>&1 && py -3 -V >/dev/null 2>&1; then
    exec py -3 "$project_dir/$script" "$@"
fi
for interpreter in python3 python; do
    if "$interpreter" -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null; then
        exec "$interpreter" "$project_dir/$script" "$@"
    fi
done
echo 'Требуется Python 3.8 или новее.' >&2
exit 1
