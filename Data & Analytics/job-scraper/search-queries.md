# Search Queries for Job Scraper

<!-- SETUP: Customize these queries based on your skills, target roles, and location -->

## Installed portal CLIs (primary for `/scrape`)

`/scrape` discovers every portal skill under `.agents/skills/*/SKILL.md` and runs its CLI first. Shipped country-agnostic CLIs include `linkedin-search` and `freehire-search`; Danish demos and any skill you add with `/add-portal` are included the same way. You do **not** need a matching `site:` line below for those CLIs to run.

The `site:` query templates in this file are the **WebSearch fallback** — for portals without a CLI, company career pages, or when a CLI fails.

**Language scope:** write every query category in every language listed in your CLAUDE.md Languages table (typically 1-2, sometimes more). A posting requiring a language you have *not* declared, as a job condition, is excluded before scoring; a posting requiring a *higher level* than you declared in a language you *do* work in is flagged for your own judgment, not excluded — see `04-job-evaluation.md`'s Language Gate, the single source of truth for this rule. Translate each category's keywords rather than machine-translating word-for-word (e.g. "Frontend Developer" -> "Desarrollador Frontend", not a literal word-for-word translation) if you work in more than one language.

## Search Sites

Primary (your market's job boards - scaffold one with `/add-portal`):
- **bdjobs.com** - Bangladesh's largest general job board. Covered by the `bdjobs-search` CLI (generated via /add-portal; personal-use-only — bdjobs' robots.txt disallows automated access, keep volume low). The `site:bdjobs.com` fallback queries below still work when the CLI is unavailable, but Google indexes little of bdjobs (its robots.txt blocks crawlers), so the CLI is the primary route
- **linkedin.com/jobs** - LinkedIn job listings (filter: Bangladesh / Dhaka); also covered by `linkedin-search` CLI
- **Employer career pages** - large RMG/accessories groups, renewable-energy firms, and conglomerates post on their own sites (Secondary route below)

Secondary (company career pages via Google):
- Direct Google searches with `site:` filters for known target companies

## Query Categories

Queries are grouped by priority. Write **each category in every language from your Languages table** (see Language scope above). Combine each query with your location terms (e.g. your city, region, or metro area) where the site supports it.

**Organize by function, not job title.** The same underlying work carries different titles across companies and markets (a "Data Scientist" role at one employer may be posted as "Insights Analyst" or "Data Consultant" at another). Name each priority category after the function it covers, and list several plausible job titles as query variants within that category rather than betting an entire priority tier on one exact title string.

### Priority 1: Head of / GM-level procurement and supply chain leadership

These match your strongest and most desired career direction.

```
site:bdjobs.com "Head of Supply Chain" Dhaka
site:bdjobs.com "Head of Procurement" Dhaka
site:bdjobs.com "GM" "Supply Chain" Dhaka
site:bdjobs.com "General Manager" "Procurement" Dhaka
site:linkedin.com/jobs "Head of Supply Chain" Bangladesh
site:linkedin.com/jobs "Head of Procurement" Bangladesh
```

### Priority 2: Procurement and supply chain domain expertise (manufacturing, renewable energy, transformation)

These match your domain expertise.

```
site:bdjobs.com "Senior Manager" "Supply Chain" Dhaka
site:bdjobs.com "Senior Manager" Procurement Dhaka
site:bdjobs.com "supply chain transformation" OR "procurement transformation" Bangladesh
site:linkedin.com/jobs "supply chain" "renewable energy" Bangladesh
site:linkedin.com/jobs "supply chain" manufacturing Dhaka
```

### Priority 3: Adjacent leadership roles - category management, procurement, operations, consulting

Adjacent roles you could pivot into.

```
site:bdjobs.com "Category Manager" Dhaka
site:bdjobs.com "Manager" Procurement Dhaka
site:bdjobs.com "Head of Operations" Dhaka
site:linkedin.com/jobs "Supply Chain Consultant" Bangladesh
```

### Priority 4: Broader net (English + Bengali titles)

Wider net. Bengali variants use the loanwords Bangladeshi postings actually use, not literal translations - senior titles usually stay in English even inside Bengali-language ads.

```
site:bdjobs.com "DGM" OR "Deputy General Manager" "Supply Chain" Dhaka
site:bdjobs.com "Director" "Supply Chain" Dhaka
site:bdjobs.com "সাপ্লাই চেইন" Dhaka
site:bdjobs.com "প্রকিউরমেন্ট" OR "ক্রয় বিভাগ" Dhaka
site:linkedin.com/jobs "Supply Chain" Dhaka Bangladesh
```

## Location Filter

When evaluating results, verify the job location is within reasonable commute distance from your home. Define acceptable areas:
- Dhaka city and Greater Dhaka (ideal - includes the Gazipur, Savar, and Narayanganj industrial belts for plant-based roles)
- Commuter-range industrial districts around Dhaka (acceptable - flag plant-based roles to confirm the commute)
- Other cities in Bangladesh (borderline - Head of / GM-level roles only; discuss before applying)
- Relocation outside Bangladesh (too far - deal-breaker: no relocation)

## Language Filter

Your working languages and levels are in CLAUDE.md's Languages table. When filtering scraped results, apply `04-job-evaluation.md`'s Language Gate: a posting requiring a language you haven't declared at all is excluded; a posting requiring a higher level than you declared in a language you do work in is not excluded, flag it clearly instead (see `job-scraper/SKILL.md`'s Step 3 "Quick Fit Assessment" for how the flag surfaces in `/scrape` output). Postings simply *written* in a language you don't work in, that don't require it on the job, are fine.

## Date Filter

Only include jobs posted within the last 14 days, or with an application deadline that has not yet passed. If a posting date cannot be determined, include it but flag as "date unknown".

## Adapting Queries

If the user specifies a focus area, select queries from the matching category and also generate 2-3 custom queries for that focus. For example:
- "/scrape [focus_area]" -> relevant category queries + custom focus-specific queries
