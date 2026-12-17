#!/bin/sh
# Run from the project root. Only committed skill files enter the archive.
set -eu
name=agent-mesh-bootstrap
if [ -n "$(git status --porcelain -- "skills/$name")" ]; then
    printf 'Commit the intended skill changes before packaging.\n' >&2
    exit 1
fi
root=$(pwd -P)
py="$root/.venv/bin/python"
check=$(mktemp -d "${TMPDIR:-$root}/mesh-package.XXXXXXXX")
trap 'rm -rf "$check"' EXIT
mkdir -p dist
git archive --format=zip --output="$check/$name.zip" HEAD:skills "$name"
unzip -q "$check/$name.zip" -d "$check"
(
    cd "$check"
    uvx --from skills-ref==0.1.1 agentskills validate "$name"
    sh "$name/scripts/inventory.sh"
    "$py" -I "$name/scripts/mesh.py" check --driver claude
    MESH_TEST_SKILL="$check/$name" "$py" -B -m unittest discover -s "$root/tests" -v
)
mv "$check/$name.zip" "dist/$name.zip"
printf 'Validated %s/dist/%s.zip\n' "$root" "$name"
