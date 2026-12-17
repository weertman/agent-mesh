#!/bin/sh
# Provisions a dedicated Python environment without host changes or model calls.
set -eu
umask 077
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)
venv="${XDG_DATA_HOME:-$HOME/.local/share}/agent-mesh/venv"
if [ ! -x "$venv/bin/python" ]; then
    if [ -e "$venv" ]; then
        printf 'Not replacing an existing directory: %s\n' "$venv" >&2
        exit 1
    fi
    if command -v uv >/dev/null; then
        uv venv --python 3.12 "$venv"
    else
        python3 -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ required"'
        python3 -m venv "$venv"
    fi
fi
py="$venv/bin/python"
if ! "$py" -I -c 'from importlib.metadata import version; import sys; sys.exit(version("mcp") != "1.30.0")' 2>/dev/null; then
    if command -v uv >/dev/null; then
        uv pip install --python "$py" 'mcp==1.30.0'
    else
        "$py" -I -m pip install 'mcp==1.30.0'
    fi
fi
"$py" -I "$root/scripts/mesh.py" check --driver hermes
printf 'Agent Mesh Python: %s\n' "$py"
