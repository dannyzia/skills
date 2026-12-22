<!-- Generated from the Command Code configuration registry. Docs: https://commandcode.ai/docs -->

# Settings reference

The executable registry is authoritative. Run `cmd config list --scope effective --json` before changing a value.

| Key | Scope | Type | Values | Description |
| --- | --- | --- | --- | --- |
| `model` | user | string | known model id | The default main-loop model for new sessions. A running session keeps its current model. Use /model to change the running session. |
| `permissions.defaultMode` | user | enum | `default`, `plan`, `auto-accept`, `dont-ask` | Default permission mode for tool usage. A long-lived host may also apply the change to its current session. "bypass" cannot be set here. |
| `theme` | user | enum | `dark`, `light`, `auto` | Terminal color theme (same setting as /theme). Auto automatically detects your terminal background and uses light or dark to match. |
| `compact-mode` | user | enum | `default`, `fast` | Auto-compact aggressiveness when context fills up (same setting as /compact-mode). |
| `auto-compact` | user | enum | `full`, `512k`, `256k`, `128k`, or any token count from 128k to 10m (e.g. 400k) | Where auto-compaction summarizes, on every model: a token ceiling, capped at 90% of each model's window. Per-model choices from /autocompact win over it. Saved to ~/.commandcode/settings.json. |
| `tree-filter-mode` | user | enum | `default`, `no-tools`, `user-only`, `labeled-only`, `all` | Default filter when opening /tree. |
| `reduced-motion` | user | boolean | `true`, `false` | Turn on to stop the working status text from shimmering and keep the launch-day intro from playing. Off unless you turn it on. |
| `on-demand-tool-descriptions` | user | boolean | `true`, `false` | Explain shell commands on permission prompts only when you press ctrl+e (default). Turn off to generate every explanation upfront. |
| `artifacts` | user | boolean | `true`, `false` | Let Command Code publish pages it builds (reports, charts, prototypes) as links you can open and share. Turn off and it never publishes one. |
| `show-hints` | user | boolean | `true`, `false` | Show short tips under the status while the agent works: rotating feature tips plus nudges when the session suggests one (context nearly full, a big paste, repeated instructions, a long task). |
| `peek-recap-diagram` | user | boolean | `true`, `false` | When a task that changed files or ran commands finishes, draw one short text diagram recapping it (one extra model call per task, same as /peek). |
| `peek-recap-delay` | user | enum | `0`, `1`, `2`, `5`, `10`, `15`, `30`, `60` | Recap a finished task only when this long passed since your last message, so a quick back-and-forth is not recapped every time (same as /peek delay). |
| `image-vision` | user | enum | `ask`, `enabled`, `disabled` | Let a text-only model read attached images by describing them with the vision model ("Ask on first use" prompts the first time you attach an image). |
| `codemode` | user | enum | `mcp`, `tools`, `off` | The codemode tool lets the model write a short code script that can call several tools and run it in one go: fewer round trips, less raw tool output in context. Scripts never edit, write, or run commands. |
| `branch-summary-skip-prompt` | user | boolean | `true`, `false` | Never ask about summarizing when switching branches in /tree. |
| `background-tasks-use-free-model` | user | boolean | `true`, `false` | When your session model is free, switch background tasks (compaction, titles, tool descriptions, etc.) to the free model. Disable it to keep using your saved feature-model choices. |
| `subagent-max-turns` | user | enum | `25`, `50`, `100`, `default`, `500`, `1000`, or any whole number from 1 to 1000 | Turns a delegated sub-agent may take before it stops (an agent file's own maxTurns wins). Saved to ~/.commandcode/settings.json; a project settings.json can only lower it. |
| `feature-model:subagents` | user | enum | known model id or `default` | Model for sub-agents that do not pin their own. Unset, they run on your current model. Value: a model id, or "default" to reset so it follows your current model. |
| `default-export-format` | user | enum | `html`, `jsonl`, `md` | Format a bare /export (no format or path) writes — an explicit /export html\|jsonl\|md\|<path> always overrides. |
| `default-share-gist-format` | user | enum | `html`, `jsonl`, `md` | Format a bare /share gist (no format argument) posts — an explicit /share gist html\|jsonl\|md always overrides. |
| `taste-learning` | user | boolean | `true`, `false` | Learn your coding style from your sessions, user-wide (same setting as /taste). |
| `show-taste-learning-in-feed` | user | boolean | `true`, `false` | Show Taste learning notices in the conversation feed. Turning this off keeps learning enabled and only hides the notices. |
| `taste-learning-project` | project | enum | `inherit`, `enabled`, `disabled` | Learn your coding style from this project only (same setting as /taste). |
| `feature-model:planning` | user | enum | known model id or `default` | Model that runs while you are in plan mode (shift+tab, /plan, or enter_plan_mode) — exploring the codebase and writing the plan. Value: a model id, or "default" to reset so the phase follows your current model. |
| `feature-model:implementation` | user | enum | known model id or `default` | Model that takes over when you approve a plan — writing the code. Only applies after a planning round. Value: a model id, or "default" to reset so the phase follows your current model. |
| `feature-model:titleGeneration` | user | enum | known model id or `default` | Names your sessions after the first exchange. Value: a model id, or "default" to reset to the curated default. |
| `feature-model:compaction` | user | enum | known model id or `default` | Summarizes long conversations when context fills up. Value: a model id, or "default" to reset to the curated default. |
| `feature-model:toolDescription` | user | enum | known model id or `default` | Writes the one-line command summaries on permission prompts. Value: a model id, or "default" to reset to the curated default. |
| `feature-model:tasteLearning` | user | enum | known model id or `default` | Learns your coding style from your sessions. Value: a model id, or "default" to reset so it follows your current model. |
| `feature-model:tasteOnboarding` | user | enum | known model id or `default` | Streams live observations during onboarding. Value: a model id, or "default" to reset to the curated default. |
| `feature-model:branchSummarization` | user | enum | known model id or `default` | Summarizes an abandoned branch when you jump away from it. Value: a model id, or "default" to reset to the curated default. |
| `feature-model:vision` | user | enum | known model id or `default` | Describes attached images so a text-only model can read them. Value: a model id, or "default" to reset to the curated default. |

Commands:

```text
cmd config list [--scope effective|user|project] [--json]   # alias: cmd config ls
cmd config get <key> [--scope effective|user|project] [--json]
cmd config set <key> <value> --scope user|project [--json]
cmd config default <key> [--json]                            # reset to the built-in default
```

Values may be JSON scalars or plain strings. The command refuses unknown keys, invalid enum values, locked settings, invalid JSON files, and unsupported scopes. `default` writes the setting's built-in fallback value using the setting's own scope. On Windows the binary is `cmdc` (bare `cmd` opens the Windows shell): `cmdc config list`.
