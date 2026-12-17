# Agent Mesh

Use one agent to set up the others with the AI subscriptions you already have. **You choose which agent leads, and you can switch as the work changes.**

![Your subscriptions → Run the setup skill → Dynamically choose who leads.](docs/agent-mesh.jpg)

[Download the skill (.zip)](https://github.com/weertman/agent-mesh/releases/latest/download/agent-mesh-bootstrap.zip) · [Read the skill](skills/agent-mesh-bootstrap/SKILL.md) · [What’s been tested](docs/verification.md)

## Start with one agent

Extract the `agent-mesh-bootstrap` folder into your agent’s skills directory. If your agent reads local files but doesn’t load skills, open the extracted folder and point it at `SKILL.md`. You don’t need a separate server to get started.

Try a read-only first pass with your own plan names:

> Use Agent Mesh to check this computer. I have Claude and ChatGPT subscriptions. Can I start in either Claude Code or Codex and ask the other for help? Show me what’s installed, what’s missing and what might cost extra. Don’t change anything or call another model yet.

When you’re ready:

> Help me set up both directions. Reuse what already works. I’ll sign in through each app. Show me which connections are configured and which you’ve actually tested.

The [subscription guide](skills/agent-mesh-bootstrap/references/providers.md) covers Claude Code, Codex, Google Antigravity and Hermes Agent with its configured provider. Your plan, app version and organization’s settings determine which connections are available.

## Dynamically choose who leads

For example, with both directions set up:

- **Start in Claude Code.** Ask Codex to turn a set of notes into a checklist.
- **Switch to Codex.** Give it the checklist and ask Claude Code to flag anything missing from the original notes.

You decide when to switch. A short [handoff](skills/agent-mesh-bootstrap/assets/HANDOFF.md) can carry the relevant context. Private chat histories don’t automatically transfer.

## Accounts and privacy

Each app keeps its own sign-in, billing and usage limits. Agent Mesh doesn’t pool quotas or switch accounts for you. A paid chat plan doesn’t necessarily include API usage. Native clients may send supplied text to their providers.

An existing integration may be enough. The [optional local MCP connector](skills/agent-mesh-bootstrap/references/bridge.md) lets one agent ask another to work on selected text. It doesn’t give the other agent a copy of your project.

[Development and packaging](ENVIRONMENT.md)
