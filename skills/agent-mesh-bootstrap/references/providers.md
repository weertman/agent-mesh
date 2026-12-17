# Matching subscriptions to local agents

A plan name helps identify the likely native client. Whether a given user can sign in, delegate a task or incur overages depends on the plan, client version and any managed settings. Current official documentation and the account's own billing view are better evidence than finding a CLI on PATH.

| What the user has | Native client | Where to check |
| --- | --- | --- |
| Google AI plan | Antigravity (`agy`) | [Plan coverage and overages](https://antigravity.google/docs/plans/) · [Sign-in](https://antigravity.google/docs/install) · [Supported integrations](https://antigravity.google/docs/faq/) |
| Claude subscription | Claude Code (`claude`) | [Setup](https://code.claude.com/docs/en/setup) · [Account sign-in](https://code.claude.com/docs/en/authentication) · [Usage rules](https://code.claude.com/docs/en/legal-and-compliance) |
| ChatGPT subscription | Codex (`codex`) | [Plan coverage](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) · [CLI setup](https://developers.openai.com/codex/cli) · [Noninteractive use](https://developers.openai.com/codex/non-interactive-mode) |
| A provider supported by Hermes | Hermes Agent (`hermes`) | [Installation](https://hermes-agent.nousresearch.com/docs/getting-started/installation) · [Configured provider](https://hermes-agent.nousresearch.com/docs/user-guide/configuration) · that provider's plan terms |

## Useful questions

- Which client does the user want to start from? Which others should it be able to call? A desktop app and its CLI can have separate settings.
- Is the selected client signed in through the intended subscription, a managed workspace, or a separately billed API? A paid chat account does not establish API credit. Native login lets the user authenticate without copying credentials into the skill.
- Does the provider support the proposed connection for this account? A supported native client invocation is different from forwarding credentials to a third party or using a subscription as an inference service.
- Where does the material go? The local connector starts a native client; the client may still transmit text to its provider and retain history. Some plans also have automatic paid overages.

A concise report could list the app, plan as reported by the user, observed sign-in state, requested directions, verification evidence and any open cost questions. No full account IDs, tokens or billing documents are needed for that summary.

For the optional connector's CLI flags and local setup, see [bridge notes](bridge.md).
