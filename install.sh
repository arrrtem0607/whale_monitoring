#!/usr/bin/env bash
# install.sh – set up the whale_monitoring project locally
set -euo pipefail

MIN_PYTHON_MAJOR=3
MIN_PYTHON_MINOR=11

# ---------------------------------------------------------------------------
# Helper: find a Python 3.11+ interpreter
# ---------------------------------------------------------------------------
find_python() {
    for candidate in python3 python python3.12 python3.11; do
        if command -v "$candidate" &>/dev/null; then
            local version
            version=$("$candidate" -c "import sys; print('%d %d' % sys.version_info[:2])" 2>/dev/null) || continue
            local major minor
            read -r major minor <<<"$version"
            if [ "$major" -gt "$MIN_PYTHON_MAJOR" ] || \
               { [ "$major" -eq "$MIN_PYTHON_MAJOR" ] && [ "$minor" -ge "$MIN_PYTHON_MINOR" ]; }; then
                echo "$candidate"
                return 0
            fi
        fi
    done
    return 1
}

echo "==> Checking Python version..."
PYTHON=$(find_python || true)
if [ -z "$PYTHON" ]; then
    echo "ERROR: Python ${MIN_PYTHON_MAJOR}.${MIN_PYTHON_MINOR}+ is required but was not found." >&2
    echo "       Install it from https://www.python.org/downloads/ and re-run this script." >&2
    exit 1
fi
echo "    Using: $PYTHON ($($PYTHON --version))"

echo "==> Installing whale_monitoring..."
"$PYTHON" -m pip install --quiet -e .
echo "    Done."

# ---------------------------------------------------------------------------
# Env file setup
# ---------------------------------------------------------------------------
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "==> Created .env from .env.example"
        echo "    Edit .env and fill in GRAPH_API_KEY and UNIV3_SUBGRAPH_ID before running."
    fi
else
    echo "==> .env already exists – skipping copy."
fi

echo ""
echo "Installation complete. Next steps:"
echo "  1. Edit .env and set GRAPH_API_KEY and UNIV3_SUBGRAPH_ID"
echo "  2. Run:  python -m whale_monitoring.cli"
echo "     or:   whales"
