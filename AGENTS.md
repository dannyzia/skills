# AGENTS.md — Skill Library at D:\My Projects\Skills

Instructions for any AI model or agent working in this folder (Claude Code,
Codex, Cursor, Gemini CLI, opencode, Hermes, or a human).

## Layout

    D:\My Projects\Skills\
    ├── AI & Agents\                 <- category folder
    ├── Data & Analytics\
    ├── design\                      <- the "Design" category (see Windows note below)
    ├── Development & Engineering\
    ├── DevOps & Infrastructure\
    ├── Documents & Office\
    ├── E-commerce & Trade\
    ├── Education & Learning\
    ├── Marketing & SEO\
    ├── Mobile\
    ├── Personal & Lifestyle\
    ├── Productivity & Business\
    ├── Resume & Career\
    ├── Science & Research\
    ├── Uncategorized\               <- keyword-miss skills awaiting review
    ├── Video, Audio & Media\
    ├── Writing & Content\
    ├── New_Skills\                  <- INTAKE folder. Drop new skills here, then run
    │   │                                _meta\process_new_skills.py to file them.
    │   └── _source_archives\        <- upstream source repos (git, auto-pulled weekly):
    │                                    Charles Skills\, botble-codex-skills\.
    │                                    NEVER modify these — only the weekly script pulls.
    ├── _meta\                       <- maintenance scripts (see below)
    ├── skill-catalog.html           <- self-contained catalog (open in any browser)
    ├── AGENTS.md                    <- this file (single source of truth)
    ├── INSTRUCTIONS.md              <- pointer to this file (kept for old references)
    ├── CLAUDE.md                    <- "@AGENTS.md" shim so Claude Code loads these rules
    └── Skills.md / new 4.md         <- user's own notes. Leave them alone.

## Rules

1. ONE SKILL = ONE FOLDER containing at least a `SKILL.md` (plus any
   references/, scripts/, assets/ subfolders). Skill folders never sit at the
   root — they live inside a category folder.
2. Adding a skill: drop it in `New_Skills\`, then run
   `python "_meta/process_new_skills.py"`. It classifies by keywords, dedupes,
   files the skill, and rebuilds the catalog. Skills matching no rule land in
   `Uncategorized\` — add keywords to the CATS list in the script or move them
   manually, then rerun. If many skills stay unclassified, suspect frontmatter
   extraction (YAML block scalars `description: >-`); extract the full block
   plus the first body paragraph before classifying.
3. Name conflicts: compare content first. Identical -> skip/delete. Different
   -> keep both, suffix the newer as `name (2)`, `name (3)`, ... Never
   overwrite without comparing.
4. WINDOWS CASE NOTE: Windows treats `design` and `Design` as the same folder.
   The Design category's real directory name is lowercase `design`. Resolve it
   as `D:\My Projects\Skills\design\`; display it as "Design" via CAT_LABEL in
   rebuild_catalog.py.
5. Never modify, rename or git-reorganize the source repos in
   `New_Skills\_source_archives\` (`Charles Skills\`, `botble-codex-skills\`).
   They are upstream git repositories; only the weekly update script pulls
   them, and `sync_charles.py` reads from Charles Skills.
6. Do not delete `_meta\` — it contains the maintenance scripts.
7. Leave `Skills.md` and `new 4.md` alone — they are the user's notes.

## Maintenance scripts (_meta\)

    python "_meta/process_new_skills.py"   # file New_Skills inbox + rebuild catalog
    python "_meta/sync_charles.py"         # pull Charles skills into categories
    python "_meta/rebuild_catalog.py"      # rescan all folders, regenerate catalog
    "_meta/update-source-skills.bat"       # weekly scheduled job: pull source repos,
                                           # sync, file, rebuild, commit & push

Source repos live in `New_Skills\_source_archives\`:
- `Charles Skills\charles-skills` (github.com/LemonFace0309/charles-skills)
- `botble-codex-skills` (github.com/zakblacki/botble-codex-skills) — its
  `skills\*` folders are copied into New_Skills by the weekly script.

The Windows Task Scheduler task "SkillSources-WeeklyUpdate" runs
`_meta\update-source-skills.bat` every Sunday 09:00. It logs to
`_meta\update-sources.log`. Recreate with:

    schtasks /Create /TN "SkillSources-WeeklyUpdate" /SC WEEKLY /D SUN /ST 09:00 ^
      /TR "D:\My Projects\Skills\_meta\update-source-skills.bat"

After ANY structural change (add / remove / rename / re-categorize / sync),
run rebuild_catalog.py so the catalog matches the disk.

## skill-catalog.html

Self-contained: all data lives in one `const DATA = [...]` array in the page's
script — fields: name, category, path, desc (first 400 chars of SKILL.md
frontmatter description) plus `name_lower`, `desc_lower`, `cat_lower` copies
used for search; keep them in sync.

Features to preserve when editing: sidebar category filter with live counts,
search box, "Load more" pagination (PAGE = 300), `esc()` HTML escaping,
clickable skill names that open the skill's folder via a `file:///` link
(folderUrl in the template), and the warm-paper card-catalog theme (unslop
method; credit Damir Sokolovsky, CC BY 4.0 — see `design/Unslop UI\`).

Edit the design only in the TEMPLATE inside `_meta/rebuild_catalog.py`, never
in the generated HTML — the next rebuild would erase it.

### Category reference (drifts; rebuild prints exact counts)

Design ~897 · Development & Engineering ~851 · Documents & Office ~602 ·
AI & Agents ~560 · Data & Analytics ~333 · Marketing & SEO ~283 ·
Productivity & Business ~190 · Video, Audio & Media ~169 · Resume & Career 111 ·
DevOps & Infrastructure 63 · E-commerce & Trade 61 · Writing & Content 32 ·
Personal & Lifestyle 28 · Science & Research 22 · Mobile 20 · Education & Learning 13

Placement conventions: equity-research/finance skills (earnings, unit
economics) -> E-commerce & Trade; agent/command integrations (Twilio, scribe,
rtms, computer-use, memory search) -> AI & Agents; genomics/bioinformatics ->
Science & Research.
