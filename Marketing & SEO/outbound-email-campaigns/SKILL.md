---
name: outbound-email-campaigns
description: "Use when sending email for the user via terminal."
version: 1.0.1
author: Hermes Agent
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [Email, SMTP, IMAP, Outreach]
    related_skills: [himalaya]
---

# Outbound Email Campaigns from the Terminal

## When to Use

Load this skill when the user asks to send, reply to, or bulk-send email from
their own account via the terminal, or when setting up terminal email access
(IMAP/SMTP) for the first time.

Sending email as the user through their own mail server (IMAP/SMTP), without
passwords ever entering the conversation. Covers account setup, single and
bulk HTML sends, and verification. The `himalaya` skill covers the CLI's own
syntax; this covers the end-to-end workflow and this user's conventions.

## Hard rules

- The mailbox password NEVER enters chat or tool output. The user enters it
  themselves via `hermes vault add`; the agent resolves it from the vault and
  writes it to a file the mail config reads. Never type a password with
  fill_input, never echo it, even when the user offers it.
- Send a `[TEST]`-prefixed email to the user's own address first and get
  explicit approval before any bulk send. Never bulk-send unapproved.
- Ask up front whether each recipient gets an individual email (recommended —
  looks personal, no address leakage) or one mail with everyone in BCC.
- Personalize the greeting with the contact person's name where the source
  list has one; fall back to `Dear Sir/Madam` where it does not.

## Setup procedure (Windows, verified)

1. Install himalaya CLI. Check `himalaya --version` FIRST: v1.x and v2.x use
   incompatible config syntax and command names (see the himalaya skill; its
   bundled references carry both).
2. DNS-check the mail hosts before configuring: the user may misremember a
   hostname (e.g. wrote `smtpp.` for `smtp.`). Verify with `nslookup`, then
   port-check 465/587 (SMTP) and 993 (IMAP) with `/dev/tcp` probes. The
   domain's MX record usually names the right mail host family.
3. Write `~/.config/himalaya/config.toml` in the syntax matching the CLI's
   major version. Point both `password.command` keys at a password file.
4. Have the user run `hermes vault add` (kind login). Warn them BEFORE they
   run it: the site origin must include a scheme (`https://smtp.host.tld`) or
   it errors with `origin must include a scheme` after they typed everything.
5. Resolve the vault handle in execute_code via
   `agent.vault_store.get_vault_store().resolve_secret(handle)` and write the
   password to the file; print only metadata (e.g. `<set:14 chars>`), never
   the value.
6. Verify with `himalaya mailbox list`. If it says `No backend matching
   'auto' is configured`, the config syntax family is wrong — do not debug
   anything else first. Then set `mailbox.alias.inbox` to the server's actual
   inbox folder name (often `Inbox`, not `INBOX`).

## Sending

- Compose as a raw message file: RFC-822 headers, `Content-Type: text/html;
  charset=utf-8`, blank line, full `<html><body>` markup — pipe to
  `himalaya message send`. The user's supplied HTML goes in byte-identical;
  only `To:` and personalization tokens vary between recipients.
- Verify delivery by re-listing the Sent mailbox afterward
  (`envelope list -m Sent -s 5` on v2), not by exit code alone.
- For the test send, prefix the subject with `[TEST]` so the user can spot it.

## This user's standing context

- Email: ziaur.rahman@indigobangladesh.com.bd (Stackmail hosting:
  smtp.stackmail.com:587 STARTTLS, imap.stackmail.com:993). Config and
  password file already in place under `~/.config/himalaya/`.
- Uses Mailbird as their desktop client; Mailbird stays the UI, terminal
  sends coexist with it via the same account.
- Runs export outreach campaigns; recipient lists often come from web-scraped
  trade-association member pages (scrape → table → dedupe → individual sends).
