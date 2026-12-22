---
name: mavis
description:
  'Mavis runtime entry point. Use this skill for any task about Mavis itself. Trigger when: user
  asks how to configure or use Mavis, list/inspect/create/update agents, inspect session history or
  lifecycle, rotate a session (`finished` means idle, not closed), choose between user/agent/project
  memory (memory ops go through the native `memory` tool; the legacy CLI memory command group is
  removed), schedule a self-reminder while waiting on CI/jobs/batch/human reply, manage hooks
  (inspect/create/test/delete), control how Feishu or Telegram routes to agents, install or inspect
  skills, or update a built-in skill (repo source is the source of truth). Also trigger on keywords:
  agent roster, session history, memory, cron, scheduled task, hook, IM routing, skill management,
  rotate session, set a reminder, wait for CI. Sub-references to read for each subproblem:
  user-guide, agent, session-and-communication, memory, cron, hook, im, skill-management.'
descriptions:
  zh-Hans:
    'Mavis 运行时入口，用于配置、管理 Agent/session/memory/cron/hook/IM/skill 等 Mavis 自身能力。'
---

# Mavis

Mavis is Mavis itself: the agent runtime, coordination layer, and operating surface behind agents,
sessions, memory, scheduled work, inbound chat routing, and skill maintenance. This skill is the
entry point for operating that system.

Most operations go through the native `mavis` tool (a model tool, not a shell command):

```text
mavis({ command: "<group> <action>", args: { ... } })
```

Groups: `agent`, `cron`, `session`. `agent_name: "me"` resolves to the current agent. Call
`mavis({ command: "<group> help" })` for the full arg reference. Memory goes through the native
`memory` tool; skills load through the native `skill` tool; hooks are plain files edited with
Read/Write/Edit. Do not shell out to a `mavis` CLI for any of these surfaces — agents must not
invoke it. Sole temporary exception: IM routing (`references/im.md`) still operates through the
`mavis im` CLI until a native IM surface ships; follow that reference as written.

## Capability Map

| Area                        | What it covers                                                                                                   | Read when you need                                                    |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| `user-guide`                | User-facing Mavis usage / configuration questions, config entry points, delegation map                           | answer “怎么配置 Mavis / Mavis 支持什么 / xxx 怎么用”                 |
| `agent`                     | Agent inventory, config, identity, visible skills                                                                | inspect or update an agent; discover what an agent can use            |
| `session-and-communication` | Session lifecycle, message history, status semantics, rotation, delegation / result reporting                    | inspect sessions; understand rotation; track delegated work           |
| `memory`                    | User / agent / project memory, topic files, cleanup model, what belongs where                                    | write memory correctly; read or structure long-term memory            |
| `cron`                      | Scheduled tasks, self-reminders, active-hours gating, polling slow operations                                    | wait for CI/jobs/human replies without blocking; run recurring checks |
| `hook`                      | Hook file locations, file shape, event payloads, matchers, gating semantics, manual testing                      | inspect or modify Mavis hooks; explain where hook files live          |
| `im`                        | Feishu / Telegram bridge status, route rules, defaults, session strategy selection                               | control how inbound chats map to agents and sessions                  |
| `skill-management`          | Skill inventory, visibility, installation, file-level create/update/delete/copy, source/runtime locations        | list, inspect, install, or manage skill files                         |
| `windows-tool-bootstrap`    | Git Bash requirement, tool detection + auto-install (python, jq, poppler, etc.), bash invocation from PowerShell | any skill script fails on Windows due to missing tools                |

## Read Map

- Need user-facing “怎么用 / 怎么配置 Mavis” questions, runtime basics, or delegation to a more
  specialized skill -> `references/user-guide.md`
- Need agent inspection, identity, or skill discovery -> `references/agent.md`
- Need session lifecycle, history, rotation, or delegation / result reporting ->
  `references/session-and-communication.md`
- Need to decide whether something belongs in agent / user / project memory ->
  `references/memory.md`
- Need recurring checks, delayed follow-up, or a self-reminder for async work ->
  `references/cron.md`
- Need hook file shape, event payloads, matchers, or manual testing -> `references/hook.md`
- Need to route Feishu or Telegram inbound traffic to the right agent/session strategy ->
  `references/im.md`
- Need to list, inspect, install, create/update/delete/copy skill files ->
  `references/skill-management.md`
- Need to install missing tools on Windows (Git Bash, Python, jq, poppler, etc.) or invoke bash
  scripts from PowerShell -> `references/windows-tool-bootstrap.md`

## Minimal Examples

Native tool calls are platform-independent — the same call shape works on macOS, Linux, and Windows.

- Inspect an agent: `mavis({ command: "agent get", args: { agent_name: "me" } })`
- List recent sessions: `mavis({ command: "session list", args: { agent_name: "me" } })`
- Read session history:
  `mavis({ command: "session messages", args: { session_id: "<sessionId>", limit: 20 } })`
- Continue a delegated task asynchronously by its `task_id` (see
  `references/session-and-communication.md`): `task_append({ task_id: "<taskId>", content: "..." })`
- Wait synchronously for one reply from an existing local session:
  `mavis({ command: "session send", args: { session_id: "<sessionId>", content: "Continue with the follow-up requirement." } })`
- Self-reminder to poll CI (see `references/cron.md`):
  `mavis({ command: "cron self", args: { cron_name: "check-ci", every: "5m", prompt: "Check CI for MR X. Running → do nothing. Pass → report; Fail → summarize." } })`
- User-requested reminder in the current conversation:
  `mavis({ command: "cron create", args: { agent_name: "me", cron_name: "morning-alarm", schedule: "0 8 * * *", timezone: "Asia/Shanghai", prompt: "Good morning! Time to start the day.", session: { mode: "sessionId", session_id: "me" } } })`
- Append agent memory:
  `memory(target=main, operation=append, content="### <topic> (<date>)\nType: feedback\n<lesson>")`
  (see `references/memory.md`)
- List hooks: glob `{{DATA_DIR}}/hooks/*.md` and `{{DATA_DIR}}/agents/<name>/hooks/*.md`, then read
  the files (see `references/hook.md`)

## Rule

Do not treat Mavis as an external business system. If the task is about operating or using Mavis
itself, start here, then read only the reference doc matching the current subproblem.

Do not create a second routing skill for Mavis usage/configuration questions. Add or adjust a
`mavis` reference instead, so this skill remains the single routing entry point for Mavis itself.
