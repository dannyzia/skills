# Cron

Cron is the only way to wait on slow external state without holding the current turn. Two use cases:
**agent self-polling** (CI / batch / human ack) and **user-facing recurring** tasks (reminders,
digests).

## Pick a command

| Need                                            | Native tool command                            |
| ----------------------------------------------- | ---------------------------------------------- |
| Agent self-polls while working a task           | `mavis({ command: "cron self", args: ... })`   |
| User-facing recurring (reminder, digest, alarm) | `mavis({ command: "cron create", args: ... })` |

Decision rule: _Did the user ask for it?_ → `cron create`. _I'm waiting on something while working?_
→ `cron self`. "Remind me to wake up at 8am" is the user asking — use `cron create`, not
`cron self`.

## `cron self` — native self-reminder shorthand

```ts
mavis({
  command: "cron self",
  args: {
    cron_name?: string,
    every: string,
    prompt: string,
    timezone?: string,
    quiet_on_skip?: boolean,
    session_id?: string,
  },
})
```

```ts
// Poll CI every 5 min, exit quietly when still running.
mavis({
  command: 'cron self',
  args: {
    cron_name: 'check-ci',
    every: '5m',
    prompt:
      'Check CI for MR !1666. Pass → report and exit. Fail → summarize and exit. Running → do nothing.',
  },
});
```

The native tool auto-injects everything you'd otherwise have to remember:

| Auto-injected                            | Source                                                                     |
| ---------------------------------------- | -------------------------------------------------------------------------- |
| `session_id`                             | Current session (`session_id` override is only for unusual manual routing) |
| Agent name                               | resolved from session                                                      |
| Cron expression                          | parsed from `every`                                                        |
| `cron_name` (when omitted)               | auto-generated `watch-<6hex>`                                              |
| Silence-on-skip gate-discipline reminder | appended to prompt                                                         |

### `every`

Natural-language duration or raw cron expression:

| Form       | Examples                   | Resolves to                       |
| ---------- | -------------------------- | --------------------------------- |
| Sub-minute | `30s`, `15s`               | `*/30 * * * * *` (6-field)        |
| Minute     | `5m`, `1m`                 | `*/5 * * * *`                     |
| Hour       | `1h`, `2h`                 | `0 * * * *`, `0 */2 * * *`        |
| Day        | `1d`, `7d`                 | `0 0 * * *`, `0 0 */7 * *`        |
| Compound   | `1h30m`, `2d12h`           | Rounded down to closest cron grid |
| Raw cron   | `*/5 * * * *`, `0 9 * * *` | Pass-through                      |

Intervals of thumb: CI 3-5 min · batch 5-10 min · humans 1-2 h.

### `quiet_on_skip`

By default the receiving session writes its skip-tick status as a
`<mavis-progress>...</mavis-progress>` block (visible to the user when they look, but **does not**
light up an unread notification) and exits — no IM, no plain chat reply. `quiet_on_skip: false` opts
out and lets the session message the user on every tick — almost always wrong.

## `cron once` — one-shot scheduled task

Use this for a single future action. It is a real one-shot scheduler path, not prompt-based
self-cleanup.

```ts
mavis({
  command: "cron once",
  args: {
    cron_name?: string,
    after?: string,       // e.g. "10m", "1h30m"
    at?: string | number, // local datetime string, ISO string, or Unix ms
    prompt: string,
    timezone?: string,
    session: { mode: "new" } | { mode: "sessionId", session_id: string },
  },
})
```

`after` and `at` are mutually exclusive. `session` is required. For a reminder requested in the
current conversation, target that conversation:

```ts
mavis({
  command: 'cron once',
  args: {
    after: '10m',
    prompt: 'Check CI once and report the result.',
    session: { mode: 'sessionId', session_id: 'me' },
  },
});
```

`session_id: "me"` resolves to the current conversation. Use `{ mode: "new" }` only when the user
asks for an independent task or a fresh conversation.

## `cron create` — full form

```ts
mavis({
  command: "cron create",
  args: {
    agent_name: "me",
    cron_name: "daily-digest",
    schedule: "0 9 * * *",
    prompt: "Generate the daily digest...",
    timezone?: string,
    active_hours?: { start?: "HH:MM", end?: "HH:MM" },
    session: { mode: "new" } | { mode: "sessionId", session_id: string },
    enabled?: boolean,
  },
})
```

Use this whenever `cron self`'s envelope is too narrow: `new`-mode session per tick, business-hours
active windows, custom schedules, or any user-initiated reminder.

```ts
mavis({
  command: 'cron create',
  args: {
    agent_name: 'me',
    cron_name: 'daily-digest',
    schedule: '0 9 * * *',
    active_hours: { start: '09:00', end: '18:00' },
    prompt: 'Generate the daily digest...',
    session: { mode: 'sessionId', session_id: 'me' },
  },
});
```

### Args (create / update)

| Arg                  | Notes                                                                                  |
| -------------------- | -------------------------------------------------------------------------------------- |
| `schedule`           | Cron expression                                                                        |
| `timezone`           | IANA name                                                                              |
| `prompt`             | Prompt body                                                                            |
| `session`            | Required for create/once; optional for update, where omission keeps the current target |
| `session.mode`       | `new` · `sessionId`                                                                    |
| `session.session_id` | Required when mode=`sessionId`; use `"me"` for the current session                     |
| `active_hours`       | `{ start: "HH:MM", end: "HH:MM" }`                                                     |
| `enabled`            | Toggle enabled state                                                                   |

`cron update` needs `cron_id` plus at least one changed field.

## Session modes

| Mode        | When                                                        | Behavior                                                                                                                                 |
| ----------- | ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `new`       | Explicitly requested independent task or fresh conversation | Fresh session per tick. Result stays in that run session.                                                                                |
| `sessionId` | Reminder in the current conversation, or agent self-polling | Runs in a specific existing session. Use `"me"` for the current conversation. Use `cron self` for agent polling when its shorthand fits. |

## Other native commands

```ts
mavis({ command: "cron list", args: { agent_name?: "me", cursor?: string, limit?: number } })
mavis({ command: "cron get", args: { cron_id: string } })
mavis({ command: "cron trigger", args: { cron_id: string } })
mavis({ command: "cron delete", args: { cron_id: string } })
mavis({ command: "cron sessions", args: { cron_id: string, cursor?: string, limit?: number } })
mavis({ command: "cron update", args: { cron_id: string, schedule?: string, prompt?: string, timezone?: string, active_hours?: object, session?: object, enabled?: boolean } })
```

## Notes

- Cron tasks are per-agent.
- `cron self` is backed by the same `CronRegistry` as `cron create` — not a replacement, just the
  recommended shorthand for self-reminder polling.
- Delivery sends the completed response to IM after agent execution; without it, the result stays in
  session / web UI.
