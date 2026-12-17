#!/bin/sh
# PATH lookup without launching agents or reading their settings.
set -eu
for cli in agy claude codex hermes; do
    if path=$(command -v "$cli"); then
        printf '%s\t%s\n' "$cli" "$path"
    else
        printf '%s\tnot on PATH\n' "$cli"
    fi
done
