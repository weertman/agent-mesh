# Agent Mesh environment

The setup guide and PATH inventory work without the connector. Connector development: Linux or macOS, Python 3.12 in `.venv`, MCP Python SDK 1.30.0. No model account is needed for these checks.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python 'mcp==1.30.0'
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -I skills/agent-mesh-bootstrap/scripts/mesh.py check --driver hermes
```

The optional connector installer uses `${XDG_DATA_HOME:-$HOME/.local/share}/agent-mesh/venv`. It prefers uv with Python 3.12 and otherwise uses Python 3.11+ with venv/pip. Registrations refer to that interpreter and the skill directory by absolute path.

Release check: `sh scripts/package.sh` at the project root packages the committed skill from HEAD into `dist/agent-mesh-bootstrap.zip` and tests the extracted folder. It uses Git, unzip, uvx and the development environment. The `skills-ref==0.1.1` distribution calls its CLI `agentskills`. Dependencies may require network access on first use. Tests use the local SDK and an executable test fixture, not model credentials.
