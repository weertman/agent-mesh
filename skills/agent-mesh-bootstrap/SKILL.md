---
name: agent-mesh-bootstrap
description: Use when setting up AI subscriptions and connecting agents.
compatibility: The guide works without a server. Optional scripts target Linux and macOS.
metadata:
  version: "0.2.0"
---

# Agent Mesh bootstrap

Help the user organize their existing AI subscriptions and connect their preferred apps on this computer. The useful outcome is a setup they understand: which account each app uses, which apps can work together, and how to change the one they work from.

These are suggestions, not a fixed sequence. The user can choose a quick audit, a fresh setup, a repair or a handoff. Their scope, provider terms and actual client capabilities are independent of this guide.

## Start with what the user has

A good opening question, if not already answered: “Which plans do you already pay for, and which apps would you like to work from?” Plan names are enough for an initial pass. Native sign-in keeps passwords, tokens and login codes out of the conversation.

`sh scripts/inventory.sh` from this folder can locate four CLIs on the current PATH without starting them. Desktop apps, other profiles and tools outside PATH may need a separate look. The presence of a binary is different from a working login.

A useful inventory might list each plan, its native app, whether it is installed and signed in, and any billing uncertainty. For example, ChatGPT and Codex are related, while Hermes uses a separately selected provider. The [provider notes](references/providers.md) link to current plan, installation and authentication guidance. The user's native account settings can clarify managed seats, quotas, overages and any separate API billing.

## Connect the apps the user chooses

- **Fresh computer:** Starting with one working agent is enough. For each missing app in scope, the agent can find the official installer for the OS, explain the proposed changes, help install it and pause for the user to sign in through that app. Native version and account-status checks can confirm the result without collecting credentials.
- **Existing computer:** Reusing an existing connector or repairing a single missing direction may be simpler than reinstalling. A private backup and a targeted change to the relevant setting help preserve unrelated configuration.
- **Direction:** The client the user is working in is the driver. Claude Code → Codex means Claude Code can ask Codex for help. Codex → Claude Code is a separate connection. For “any app can lead,” consider each requested pair in both directions, including clients that may work as a driver but not as a worker.
- **Method:** A supported native integration may already fit. The [optional local MCP connector](references/bridge.md) offers another path for tasks on selected text. An inventory, a native setup or a handoff can all work without installing that connector.

Existing authorization can cover multiple apps and steps. A targeted question helps when a change would expand scope, send private data somewhere new or incur unexpected costs. An unresolved plan or login can be noted against the affected direction while independent work continues. Separate native sessions keep each provider's limits and billing visible.

## Show what is ready

A concise answer for one connection, or a table for many, can distinguish **installed**, **signed in**, **configured** and **tested**. A host listing supports a configuration claim; an actual task result from the chosen driver supports a live test claim for that direction. For an audit, local evidence may be enough. For a user-approved live test, a short non-sensitive sample such as turning two meeting notes into a checklist can exercise the connection.

Useful final details include where to start, which directions worked, the next sign-in or billing question, and how to undo any changes. A user who wants only an audit may prefer a brief answer without setup, authentication or live calls.

## Change the orchestrator

The user can open another configured app and continue there. A brief message, existing project notes or the optional [handoff template](assets/HANDOFF.md) can capture current work, active jobs and the next action. Checking the working tree helps avoid two clients editing the same files. Switching the app in charge does not transfer subscription allowances or private chat history.
