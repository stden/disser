#!/bin/sh
# Русский BDD, полнота покрытия и чувствительность к намеренным ошибкам.
set -eu
cd "$(dirname "$0")/.."
quick=false
if [ "${1:-}" = "--quick" ]; then
    quick=true
    shift
fi
python3 -m bdd.inventory
python3 -m behave "$@"
if [ "$quick" = false ]; then
    python3 -m bdd.mutations
fi
