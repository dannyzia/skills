---
name: bdjobs-search
version: 1.0.0
description: >
  Use this skill whenever the user wants to search for jobs in Bangladesh —
  open positions, vacancies, and hiring on bdjobs.com, the country's largest
  job board. Invoke for Dhaka or anywhere in Bangladesh, across any sector or
  role (procurement, supply chain, garments/RMG, engineering, finance, NGO,
  IT, etc.), in English or Bengali. Trigger phrases: bdjobs, jobs in Bangladesh,
  jobs in Dhaka, Bangladesh job search, chakri, "বাংলাদেশে চাকরি", "চাকরির
  খবর", "ঢাকায় চাকরি", look up this bdjobs posting.
context: fork
enabled: true  # set to false to keep this portal installed but have /scrape skip it
allowed-tools: Bash(bun run .agents/skills/bdjobs-search/cli/src/cli.ts *)
---

# Bdjobs Search Skill

Search live job listings on **bdjobs.com**, Bangladesh's largest job board, via the
JSON APIs its own web app calls. English and Bengali postings both surface (Bengali
titles are carried separately in results). No authentication, no API key, and
**zero runtime dependencies** — it runs with just `bun`.

## ⚠️ Personal use only

bdjobs' robots.txt disallows automated access sitewide (`User-agent: * / Disallow: /`)
on every host, and this CLI is not an offered third-party API. Keep volume low — a
`/scrape` run's handful of searches plus detail fetches on promising hits — and do
**not** use it commercially or for bulk data collection. Run it on your own
responsibility.

## When to use this skill

- Search for job openings anywhere in Bangladesh (or a specific district: Dhaka, Gazipur, Narayanganj, Chattogram…)
- Filter by recency (posted within the last 1 / 7 / 14 / 30 days)
- Get the full description, salary range, education/skill requirements, and apply instructions for a specific posting

## Commands

### Search job listings

```bash
bun run .agents/skills/bdjobs-search/cli/src/cli.ts search [flags]
```

Key flags:
- `--query <text>` / `-q <text>` — keyword search (title, skill, role). Works in English; Bengali keywords match Bengali postings.
- `--location <text>` / `-l <text>` — workplace filter, spelled as bdjobs spells it: `"Dhaka"`, `"Gazipur"`, `"Narayanganj"`, `"Chattogram"`. **Optional** — omit for nationwide results (unlike most portals, bdjobs has no required location).
- `--jobage <days>` — posted within N days: `1`, `7`, `14`, `30`. Omit for all postings.
- `--page <n>` — page number (1-indexed, 50 results per page).
- `--limit <n>` / `-n <n>` — cap total results emitted (client-side).
- `--format json|table|plain` — default `json`.

### Fetch full job detail

```bash
bun run .agents/skills/bdjobs-search/cli/src/cli.ts detail <id|url> [--format json|plain]
```

`id` is the job ID from `search` results (e.g. `1540406`). You may also pass a full
`bdjobs.com/h/jobs/jobdetails/<id>` URL. Returns the full description, education and
skill requirements, salary range, benefits, company info, and apply instructions.

## Usage examples

```bash
# Supply chain roles in Dhaka, last 14 days
bun run .agents/skills/bdjobs-search/cli/src/cli.ts search -q "supply chain" -l "Dhaka" --jobage 14 --format table

# Senior procurement roles nationwide
bun run .agents/skills/bdjobs-search/cli/src/cli.ts search -q "Head of Procurement" --format table

# Bengali keyword search
bun run .agents/skills/bdjobs-search/cli/src/cli.ts search -q "সাপ্লাই চেইন" -l "Dhaka" --format table

# Industrial-belt factory roles (Gazipur)
bun run .agents/skills/bdjobs-search/cli/src/cli.ts search -q "GM supply chain" -l "Gazipur" --jobage 30 --format table

# Full details for a specific posting
bun run .agents/skills/bdjobs-search/cli/src/cli.ts detail 1540406 --format plain
```

## Output formats

| Format | Best for |
|--------|----------|
| `json` | Default — programmatic use, passing IDs to `detail` |
| `table` | Quick human-readable scanning |
| `plain` | Reading a single job's full detail (`detail` command) |

Search JSON shape: `{ "meta": { "count", "page", "total", "totalPages" }, "results": [...] }`
where each result carries `id`, `title`, `company`, `location`, `date` (ISO posting
date), `url`, `deadline`, `salary`, `vacancies`, and `titleBng` (Bengali title, when present).

All errors are written to **stderr** as `{ "error": "...", "code": "..." }` and the process exits with code `1`.

## Notes

- Data is from bdjobs' own JSON APIs (`gateway.bdjobs.com`) — the same endpoints the bdjobs web app calls. No credentials required.
- Page size is fixed at 50 results per page (`rpp=50`).
- The detail subsystem **lags the search index**: a posting under roughly 24 hours old (and any expired one) can return "not found" from `detail` even though `search` shows it. This is normal — `detail` then exits 0 with null fields and a `note`, because search results already carry the full description inline.
- `search` results carry the posting's full description server-side, so a keyword hit on "supply chain" can match description text, not just the title.
- Salary in search results is bdjobs' display string (often Bengali numerals like "আশু বেতন" or "Negotiable"); `detail` adds structured `JobSalaryMinSalary`/`JobSalaryMaxSalary` when the employer filled them.
- bdjobs may rate-limit; the CLI retries 429/5xx with exponential backoff. Keep volume low (see the personal-use note above).
