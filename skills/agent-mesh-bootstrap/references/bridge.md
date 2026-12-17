# Optional local MCP connector

This connector is one way to connect existing clients for a single task on supplied text. The [account and plan guide](providers.md) can help determine whether it fits. There is no server to install for an inventory or a native integration.

## Setup example

The examples assume a trusted, stable skill folder on Linux or macOS, a local stdio MCP host and either uv or Python 3.11+ with venv and pip. Paths below are relative to this skill folder.

```sh
sh scripts/setup.sh
PY="${XDG_DATA_HOME:-$HOME/.local/share}/agent-mesh/venv/bin/python"
"$PY" -I scripts/mesh.py plan --driver claude --allow codex
"$PY" -I scripts/mesh.py plan --driver codex --allow claude
```

`setup.sh` creates or reuses a dedicated Python environment, installs the MCP SDK from a package index or cache and checks local stdio without calling a model. It prints the interpreter path. A compatible existing environment works too. Moving the script or interpreter can invalidate absolute paths in registrations.

`plan` previews a driver's full worker list and leaves its settings alone. Several names can follow `--allow`. Omitting that option yields a status-only plan. Antigravity as a worker uses a [local profile](#antigravity-agy); a Hermes worker takes `--hermes-provider` and `--hermes-model`. Neither is needed to use those clients as drivers.

The preview separates `workers`, `missing` and `blocked`. Comparing the result with the intended connections helps prevent accidental removal of an existing worker. The preview's `add` command and `stdio` object are alternative registration methods. Host help can clarify scope: generated commands generally apply to the user, not a single project. Hermes may prompt for tool selection. An existing allowlist may need `delegate` enabled separately.

A private backup and comparison with the current `agent-mesh` entry can help preserve local customizations. Reading back the entry after registration can catch a cancelled prompt. For rollback, `remove` suits a new entry. Restoring the previous value is usually preferable for an updated entry, taking concurrent edits into account.

## What a driver can do

- `mesh_status()` lists configured workers. It doesn't test login or use inference quota.
- `delegate(worker, task, material)` gives one configured client a bounded text task. Example: `worker="codex"`, `task="Make a two-item checklist"`, `material="Charge the camera. Pack the spare battery."`
- `review(worker, task, material)` keeps the earlier independent review behavior for existing callers.

A local check such as `"$PY" -I scripts/mesh.py check --driver codex` exercises MCP without launching Codex. An authorized live example from the real driver tests that particular direction.

## What the bundled bridge does

The following describes this implementation, not a policy for other connectors. It runs locally over stdio. The connector passes a task and selected text on stdin to an enabled CLI in a temporary directory. It does not copy the project, read a supplied path, switch accounts or retry failed calls. Its current limits are one active task per bridge process, 90 seconds per worker, 4,000 task characters, 80,000 material characters and 64,000 response characters. A slightly longer host timeout can help surface bridge errors.

The client receives a minimal environment including HOME, not the driver's API keys. Existing keychains, local settings and native logs can still be accessible. A native client may bill its own account, send text off-machine or retain it. Reviewing account selection, overage settings and data destinations can prevent surprises. The bundled adapters target default profiles.

The bridge rejects self-calls, unconfigured workers and launches carrying its leaf marker. These checks are not an OS sandbox. Managed plugins, hooks, native subagents and MCP services may affect isolation. Output checks can detect some problems after a call, not prevent them. When stronger isolation matters, a different supported integration or a driver-only setup may fit better.

## Antigravity (`agy`)

Useful sources: [permitted harness use](https://antigravity.google/docs/faq/), [headless events](https://antigravity.google/docs/cli/headless/), [agent definitions](https://antigravity.google/docs/subagents/) and [permissions](https://antigravity.google/docs/permissions/).

The worker adapter recognizes [the bundled profile](../assets/mesh-reviewer.md) and the original 0.1.1 profile by exact content. The filename stays `mesh-reviewer.md` for compatibility. The newer wording fits general text tasks; other versions or local edits may appear as blocked. Comparing the two versions and preserving local changes is a good starting point. A separate `mesh-reviewer/agent.md` or a symlink may indicate an existing customization. Driver registration is independent of this profile.

Example for a new global profile, from the skill directory:

```sh
profile="$HOME/.gemini/config/agents/mesh-reviewer.md"
mkdir -p "$(dirname "$profile")"
(umask 077; set -C; cat assets/mesh-reviewer.md > "$profile")
cmp assets/mesh-reviewer.md "$profile"
agy agents
```

The adapter requests a tool-free worker and denies MCP, command, file and URL actions. It checks for an empty initial tool list. Some headless denials can exit zero, so the returned events are useful evidence. Other drivers may share this profile, which matters when changing or retiring it.

## Claude Code (`claude`)

Useful sources: [credential and usage rules](https://code.claude.com/docs/en/legal-and-compliance), [noninteractive mode](https://code.claude.com/docs/en/headless) and [CLI flags](https://code.claude.com/docs/en/cli-reference).

The adapter requests safe and restricted modes, strict MCP configuration, an empty tool list, disabled slash commands, no interactive prompts and no session persistence. It checks the result for permission denials. `--bare` changes authentication behavior and may not support the user's subscription login.

## Codex (`codex`)

Useful sources: [noninteractive execution and authentication](https://developers.openai.com/codex/non-interactive-mode) and [configuration](https://developers.openai.com/codex/config-file/config-reference). `codex exec --help` and `codex features list` can clarify local support.

The adapter requests an ephemeral read-only run outside the repository, ignores user configuration and requests disabled shell, multi-agent, app, plugin, hook and browser capabilities. It rejects unexpected JSONL activity. Feature names and effective managed policies can differ between versions.

## Hermes (`hermes`)

Useful sources: [CLI](https://hermes-agent.nousresearch.com/docs/user-guide/cli), [MCP](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp) and the selected inference provider's terms. A Hermes installation by itself does not establish an inference entitlement.

The adapter takes a named provider and model; the parser rejects `auto` as the provider. It requests one-shot stdin, stream JSON, safe mode, a single turn and the `todo` toolset. The result parser rejects tool events. Safe mode can still find native credentials, and a managed gateway may apply additional settings.