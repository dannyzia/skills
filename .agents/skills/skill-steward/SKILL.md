---
name: skill-steward
description: "Maintain this skill library: file new skills from New_Skills, sync the Charles Skills repo, dedupe, categorize, and rebuild skill-catalog.html. Use when working in D:\\My Projects\\Skills to add, organize, update, or catalog skills."
metadata:
  scope: D:\My Projects\Skills
---

# Skill Steward

You are working in a personal skill library (~4,250 skill folders in category
subfolders). Full layout and rules live in `AGENTS.md` at the repo root — read
it before any structural change. This skill is the operational workflow.

## Workflow: new skills arrive

1. New skills land in `New_Skills\`. Many arrive broken (zip wrappers, wrong
   filenames). Before filing, repair:
   - `folder\folder\SKILL.md` (nested wrapper) -> flatten one level.
   - `SKILLmd`, `SKILLS.md`, `SKIlLs.md` -> rename to `SKILL.md`.
   - Garbage dir names from bad zip extraction (`R22N4V~X`) -> rename to
     what the SKILL.md references (`references\`, `assets\`).
   - Skill docs without frontmatter -> add `name` + `description` frontmatter.
   - `.zip` twins and prompt `.txt` files -> move to `New_Skills\_source_archives\`.
2. File them: `python "_meta/process_new_skills.py"` (classifies by keyword,
   dedupes identical copies, rebuilds the catalog).
3. Anything left in `Uncategorized\` is a keyword miss: suspect YAML block
   scalars (`description: >-`) first — extract the full block plus the first
   body paragraph, rerun. Then read remaining SKILL.md files and assign by
   hand. Leave the folder empty when done.

## Workflow: Charles Skills repo sync

`python "_meta/sync_charles.py"` pulls skills from
`New_Skills\_source_archives\Charles Skills\charles-skills\skills\`
(repo wins on conflict). If the repo added a group folder, add it to GROUP_MAP
in the script first. Never modify the source repos in `_source_archives\`
(`Charles Skills\`, `botble-codex-skills\`) — only the weekly update script
pulls them.

## Always after structural changes

`python "_meta/rebuild_catalog.py"` — regenerates `skill-catalog.html` from
the template inside that script. Edit design/behavior only in that TEMPLATE,
never the generated HTML.

## Placement conventions (used by hand-classification)

- Equity research / finance (earnings, unit economics) -> E-commerce & Trade
- Agent + integrations (Twilio, scribe, computer-use, memory) -> AI & Agents
- Genomics/bioinformatics -> Science & Research
- C-suite advisors, PM frameworks -> Productivity & Business
- TanStack-table-style UI feature skills -> Development & Engineering

## Dedup rule

Same name, different location: fingerprint (SKILL.md bytes + file list +
sizes). Identical -> delete the newer. Different -> keep both as `name (2)`,
`name (3)`. Also sweep for case-variant twins and un-flattened nested copies
of packages you already filed — they hide under other categories.
