---
name: design-md
description: On-demand DESIGN.md design systems from VoltAgent/awesome-design-md — fetch a real brand's extracted design tokens (Stripe, Linear, Apple, Nike, 70+ more) into the session and design/build against it. Use when the user types /design-md, asks to build UI "like <brand>", or wants a brand's design system applied. `--save` writes it to the project root.
---

# design-md — real-brand design systems on demand

Fetch a DESIGN.md (a plain-text design system document: colors, typography,
components, layout, do's/don'ts, agent prompt guide) from the
VoltAgent/awesome-design-md catalog and use it as the design reference for
this session.

## URL contract

One file per brand, on raw GitHub:

```
https://raw.githubusercontent.com/VoltAgent/awesome-design-md/main/design-md/<slug>/DESIGN.md
```

- `<slug>` is all lowercase; dots are kept (`linear.app`, `mistral.ai`,
  `x.ai`, `opencode.ai`, `together.ai`); hyphens mark variants and eras
  (`bmw-m`, `dell-1996`, `nintendo-2001`).
- Fetch with the Bash tool: `curl -sL --fail <url>` (or PowerShell
  `Invoke-WebRequest`). Files are ~10–20 KB.
- A 404 means the slug is wrong or the repo gained brands after this skill
  was written — see *Unknown brand* below. Never retry a guessed URL twice.

## Invocation

**No arguments** — print the catalog below grouped by category and ask which
brand to load.

**`<brand>`** — e.g. `/design-md stripe`:
1. Normalize to a slug (lowercase, spaces to hyphens) and match it against
   the catalog.
2. Fetch the raw URL.
3. Read it fully into context, then confirm with one line: the brand's
   signature look (palette anchor, type feel, layout character).
4. From then on, design and build every UI artifact in this session against
   that DESIGN.md — its colors, typography, spacing, components, and
   do's/don'ts. If the platform or project forces a deviation, state it
   explicitly rather than drift silently.

**`--save`** (with a brand) — additionally write the fetched file to the
project root as `DESIGN.md`. If one already exists there, ask before
overwriting.

**Unknown brand** — fetch the live catalog and offer the closest matches:

```
curl -sL https://api.github.com/repos/VoltAgent/awesome-design-md/contents/design-md
```

## Catalog (74 brands, snapshot 2026-10)

- **AI & LLM Platforms:** claude, cohere, elevenlabs, lovable, minimax, mistral.ai, ollama, runwayml, together.ai, voltagent, x.ai
- **Developer Tools:** composio, cursor, expo, mintlify, opencode.ai, posthog, raycast, replicate, resend, sanity, sentry, vercel, warp
- **Backend, Database & DevOps:** clickhouse, hashicorp, mongodb, supabase
- **Productivity & SaaS:** airtable, cal, clay, intercom, miro, notion, slack, superhuman, zapier
- **Design & Creative Tools:** figma, framer, webflow
- **Fintech & Crypto:** binance, coinbase, kraken, mastercard, revolut, wise
- **E-commerce & Consumer:** airbnb, nike, shopify, starbucks, uber, pinterest, spotify, theverge, wired, apple, meta, nvidia, playstation, spacex, hp, ibm
- **Automotive:** bmw, bmw-m, bugatti, ferrari, lamborghini, renault, tesla
- **Retro Web:** dell-1996, nintendo-2001

## Notes

- These are extracted CSS values from public sites (MIT-licensed repo) —
  reference material, not official brand kits; brand names are trademarks of
  their owners. Never present the result as an affiliation.
- While a DESIGN.md is loaded, its *Agent Prompt Guide* section is binding
  guidance for the design work in this session.
- Complements the installed taste skills (`design-taste-frontend`,
  `stitch-design-taste`, …): those generate original directions; this skill
  supplies real-brand references.
