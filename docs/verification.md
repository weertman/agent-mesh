# What’s been tested in Agent Mesh 0.2.0

The release checks exercise the packaged skill on Linux without using a model account. They do not establish that a particular subscription covers a connection.

| Check | What it verifies |
| --- | --- |
| Skill package | The extracted folder passes the Agent Skills validator and the inventory script can run without the connector. |
| Optional connector | A local MCP client connects over stdio and discovers `mesh_status`, `delegate` and `review`. |
| Task delivery | A local echo fixture receives a planning task and the supplied text without an extra review instruction. The suite also checks the separate review behavior. |
| Failure handling | Tests exercise input limits, rejected calls, environment filtering, repeat delegation, timeouts and response parsing. |

[Development and packaging](../ENVIRONMENT.md) explains how to reproduce these checks with `sh scripts/package.sh`.

## What still depends on your setup

A listed connection is **configured**. A completed task from the actual app is evidence that **one direction worked**. For example, Claude Code asking Codex for a checklist doesn’t test whether Codex can ask Claude Code for help.

No live subscription-backed connection or macOS installation was tested for this release. If you want to try a live connection, a short, non-sensitive sample is enough. The [plan guide](../skills/agent-mesh-bootstrap/references/providers.md) lists sign-in, cost and usage questions worth checking first.

Local diagnostic output can include usernames, installation paths and account details. Redact those before posting a bug report.
