# bdjobs-cli

CLI for searching jobs on **bdjobs.com**, Bangladesh's largest job board, across
any sector — English and Bengali postings both.

**Data source**: bdjobs' own JSON APIs on `gateway.bdjobs.com` (`JobSearch/GetJobSearch`
and `JobSubsystem/jobDetails`) — the endpoints the bdjobs web app itself calls.
**Authentication**: None required.
**Dependencies**: None (plain `bun` + `fetch`). `bun install` is optional and only pulls dev type defs.

> **Personal use only.** bdjobs' robots.txt disallows automated access sitewide
> (`User-agent: * / Disallow: /` on every host) and this is not an offered
> third-party API. Keep volume low, don't use it commercially or for bulk data
> collection, and run it on your own responsibility.

## Installation

```bash
cd .agents/skills/bdjobs-search/cli
bun install   # optional — only installs TypeScript dev types
```

The CLI runs without any install because it has zero runtime dependencies.

## Commands

| Command | Description |
|---------|-------------|
| `search` | Search for job listings (query and location both optional — omit `-l` for nationwide) |
| `detail` | Fetch full detail for a single job listing |

`search` accepts `--format json|table|plain` (default `json`); `detail` accepts `--format json|plain`.
All errors are written to **stderr** as `{ "error": "...", "code": "..." }` with exit code `1`.

## Quick examples

```bash
# Supply chain roles in Dhaka, last 14 days
bun run src/cli.ts search -q "supply chain" -l "Dhaka" --jobage 14 --format table

# Bengali keyword search
bun run src/cli.ts search -q "সাপ্লাই চেইন" -l "Dhaka" --format table

# Nationwide senior procurement roles
bun run src/cli.ts search -q "Head of Procurement" --format table

# Full detail for one job
bun run src/cli.ts detail 1540406 --format plain
```

See `../SKILL.md` for the full flag reference and the robots.txt note.

## Search flags

| Flag | Alias | Description |
|------|-------|-------------|
| `--query` | `-q` | Keywords (title / skill / role; English or Bengali). |
| `--location` | `-l` | Workplace filter as bdjobs spells it: `"Dhaka"`, `"Gazipur"`, `"Chattogram"`. Optional. |
| `--jobage` | | Posted within N days: `1`, `7`, `14`, `30`. |
| `--page` | | 1-indexed page (50 results/page). |
| `--limit` | `-n` | Cap results emitted. |
| `--format` | | `json` \| `table` \| `plain`. |

## Quirk: detail lags search

The detail subsystem does not know postings under roughly 24 hours old (and drops
expired ones), while `search` shows them immediately — and search results already
carry the full description inline. `detail` on such an ID exits 0 with null fields
and a `note` rather than an error, so a scrape run's detail pass on brand-new hits
never reads the lag as a broken portal.
