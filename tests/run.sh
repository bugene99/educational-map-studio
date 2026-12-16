#!/usr/bin/env sh
# Uso: ./tests/run.sh [opciones de pytest]            suite funcional (excluye rendimiento)
#      EMS_SUITE=performance ./tests/run.sh [...]     solo rendimiento, sin otras cargas concurrentes
#      EMS_SUITE=all ./tests/run.sh [...]             ambas en una invocación (no recomendado para medir)
# No se admite ejecución en paralelo (-n / pytest-xdist): comparten navegador y servidor por sesión.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1

PYTHON=${EMS_PYTHON:-python}
if ! "$PYTHON" -c 'import playwright, fitz, pyproj, shapely, PIL, numpy' 2>/dev/null; then
    echo "error: '$PYTHON' no tiene las dependencias de las pruebas." >&2
    echo "Activa el entorno virtual de tests/README.md (pip install -r tests/requirements.txt) o define EMS_PYTHON." >&2
    exit 2
fi
case "${EMS_SUITE:-functional}" in
    functional) selection="not performance" ;;
    performance) selection="performance" ;;
    all) selection="" ;;
    *) echo "error: EMS_SUITE debe ser functional, performance o all" >&2; exit 2 ;;
esac
for argument in "$@"; do
    case "$argument" in
        -n|-n[0-9]*|--numprocesses*|-m|-m?*)
            echo "error: no pases $argument; usa EMS_SUITE para elegir la suite y no ejecutes en paralelo." >&2
            exit 2 ;;
    esac
done
if [ -n "$selection" ]; then
    exec "$PYTHON" -m pytest -m "$selection" "$@"
fi
exec "$PYTHON" -m pytest "$@"
