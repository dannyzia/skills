---
name: design-tool-router
description: >-
  Routes UI/design work to the right installed tool. Consult BEFORE starting any
  frontend, UI, design, branding, restyling, audit, or browser-automation task:
  this project has 9+ overlapping design tool families (impeccable, ui-ux-pro-max,
  taste-skill family, awesome-design-md cache, skillui, playwright-cli,
  webgpu-threejs-tsl, scroll-linked motion via scroll-3d-animations +
  threejs-parallax) — this skill decides which one(s) apply so the agent doesn't
  stack conflicting guidance. Triggers: design, redesign, build page, landing page,
  dashboard, polish, audit, critique, make it look like X, palette, fonts,
  banner, slides, browser test, screenshot, WebGPU, Three.js, parallax,
  scroll animation, scroll-driven.
---

# Design & UI Tool Router

This project has many overlapping design tools. **Read this first, pick deliberately,
load only the winners** — stacking several full skill bodies produces conflicting
typography/color/motion rules.

## Decision order — first match wins

1. **Scroll-linked motion?** (reveal-on-scroll, parallax layers, sticky
   storytelling, scroll progress UIs, pinned scenes, horizontal-on-vertical,
   smooth-scroll inertia)
   → `scroll-3d-animations` for the motion layer — native CSS
   `animation-timeline` / GSAP ScrollTrigger / Framer Motion `useScroll` / Lenis.
   It governs *behavior*, not style, so it stacks with the aesthetic picks below.

2. **Three.js 2.5D parallax scene?** (layered transparent PNGs on planes inside
   a card / media container, mouse-driven + scroll drift)
   → `threejs-parallax`. Owns that pattern end-to-end.

3. **WebGPU / other Three.js / TSL shaders / GPU compute / node materials?**
   → `webgpu-threejs-tsl`. Exclusive for this domain; no other design skill applies.

4. **"Make it look like <real product>"** (Linear, Notion, Stripe…)?
   → **awesome-design-md cache** — `ls ~/.claude/vendor/awesome-design-md/design-md/`
   and read `design-md/<site>/DESIGN.md`. 74 real design systems, offline.
   **Not in the cache but the site is reachable?** → **skillui** extracts one:
   `skillui --url <url> --format design-md --out <folder>` (also `--repo`, `--dir`;
   emits `CLAUDE.md` + `SKILL.md` + `DESIGN.md` + tokens). Copy the generated
   `DESIGN.md` into the project and proceed as if it came from the cache.

5. **New UI from scratch, no reference product** (new page, new app section,
   "design a dashboard for X")?
   → **ui-ux-pro-max** to select the design system (style, palette, fonts, industry
   reasoning). Installed as a *plugin*, not a project skill, so resolve the engine
   rather than assuming a path:
   ```bash
   UUPM=$(find ~/.claude/plugins/cache -path "*skills/ui-ux-pro-max/scripts/search.py" | head -1)
   python "$UUPM" "<industry/keywords>" --design-system -p "<Project>"
   ```

6. **Existing UI is live but underwhelming / generic AI slop**?
   → **impeccable** (`/impeccable:audit` for the diagnosis, `/impeccable:polish` for
   the fix pass). For a full visual overhaul (not just polish), add
   `redesign-existing-projects` (taste family) for the upgrade playbook.

7. **Style is decided; need the build to not come out generic**?
   → ONE taste-family skill matching the target aesthetic:
   `high-end-visual-design` (agency-grade default), `minimalist-ui`,
   `industrial-brutalist-ui`, `stitch-design-taste` (writes DESIGN.md-style
   constraints), `gpt-taste` (GSAP/AIDA landing pages). Use `image-to-code` /
   `imagegen-frontend-web` only when the user wants mock images first.
   `full-output-enforcement` stacks with any of these when output truncation risk
   is high (large single-file pages).

8. **Brand identity, banners, decks, slides** (not app UI)?
   → `brand` (voice/identity), `banner-design` (social/ad/hero assets),
   `slides` (HTML presentations), `design` / `design-system` / `ui-styling`
   (ui-ux-pro-max companions: tokens, shadcn/Tailwind styling; `design` also
   does AI logo + icon generation, corporate identity programs, and social
   photos). All six ship inside the ui-ux-pro-max plugin.

9. **Browser automation, E2E debugging, verification**?
   → **playwright-cli** (`open`, `goto`, `snapshot`, `click <ref>`, `type`,
   `screenshot`, `show` dashboard). Per-project sessions via `-s=<name>`:
   `playwright-cli -s=authenticator-dashboard open <url>`. This is the
   verification leg of every pipeline — screenshot after the polish pass.

10. **URL/repo design extraction already covered by the cache?** Skip skillui;
    the cache is cheaper and offline.

## The tool families

| Tool | Role | Invocation |
|---|---|---|
| **impeccable** | Process: audit → polish → live browser iteration + detector hooks on every UI edit | `/impeccable:audit`, `/impeccable:polish`, `/impeccable:critique`, `/impeccable:init` |
| **ui-ux-pro-max** | Generator: pick style/palette/fonts/industry rules; produces a design-system spec | `python "$UUPM" "<query>" --design-system -p "<name>"` (see rule 5) |
| **taste-skill family** | Execution taste: anti-slop rules for specific aesthetics + variance dials | Auto-loads by name (e.g. `design-taste-frontend`, `minimalist-ui`) |
| **awesome-design-md cache** | Reference: 74 real DESIGN.md systems at `~/.claude/vendor/awesome-design-md` | `ls` + read `<site>/DESIGN.md`; refresh: `git -C ~/.claude/vendor/awesome-design-md pull --ff-only` |
| **skillui** | Extractor: clone any site/repo's design system into agent files | `skillui --url <url>` / `--repo` / `--dir` (+ `--mode ultra` with Playwright chromium) |
| **playwright-cli** | Verify: browser automation, screenshots, E2E debugging | `playwright-cli open <url>`, `snapshot`, `screenshot`, `show`; skill auto-loads from `~/.claude/skills/playwright-cli` |
| **webgpu-threejs-tsl** | WebGPU/Three.js/TSL only | Auto-loads on WebGPU tasks |
| **scroll-3d-animations** | Build: scroll-linked motion — CSS scroll timelines, GSAP ScrollTrigger, Framer Motion, Lenis | Auto-loads on "scroll animation"/"scroll-driven"/"pinned"/"parallax layers" mentions |
| **threejs-parallax** | Build: Three.js 2.5D parallax scenes (layered transparent PNGs, mouse + scroll drift) | Auto-loads on "parallax"/"2.5D"/layered-image mentions |

## Standard pipelines

**A. New page, no reference:** ui-ux-pro-max (tokens) → one taste skill (execution)
→ build → impeccable `/impeccable:polish` → playwright-cli screenshot verify.
Motion-heavy page? Add `scroll-3d-animations` at the build step.

**B. "Like <product>":** cache or skillui DESIGN.md → build against it → impeccable
`/impeccable:audit` to catch drift from the reference → playwright-cli verify.

**C. Overhaul of existing UI:** impeccable `/impeccable:audit` first (baseline) →
`redesign-existing-projects` playbook → rebuild → impeccable polish → verify.

## Arbitration notes

- **impeccable vs taste family:** impeccable is a *process* (audit/polish commands +
  edit hooks + live browser iteration); taste skills are *style guidance* during the
  build. They combine; they don't compete.
- **webgpu-threejs-tsl vs threejs-parallax:** the layered-PNG 2.5D parallax
  pattern → `threejs-parallax` (it owns the full recipe: sRGB color space,
  renderOrder, drift factors). Every other Three.js/WebGPU/TSL task →
  `webgpu-threejs-tsl`, still exclusive for that domain.
- **threejs-parallax vs scroll-3d-animations:** a parallax *scene inside a media
  container* → `threejs-parallax` (it has its own scroll drift); *page-level
  scroll choreography* (section reveals, pinning, progress rails, Lenis) →
  `scroll-3d-animations`. They combine cleanly: ScrollTrigger choreographs the
  section, threejs-parallax runs the card's scene.
- **scroll-3d-animations is a local personal skill** (`~/.claude/skills/scroll-3d-animations`),
  hand-editable and versioned by you. No plugin syncs it, so nothing overwrites it.
- **ScrollSmoother vs Lenis:** both smooth the scroll. Pick one — do not stack.
  GSAP ≥3.15 ships ScrollSmoother / SplitText / MorphSVG free in the public npm
  package, so ScrollSmoother is a legitimate Lenis alternative, not a paid extra.
- **ui-ux-pro-max vs awesome-design-md:** pro-max *generates* a design system from
  rules; design-md *copies* a real product's system. "Like X" → design-md.
  "Design something for Y industry" → pro-max.
- **Load at most one taste skill per task** — two gives contradictory dials
  (DESIGN_VARIANCE, MOTION_INTENSITY, VISUAL_DENSITY).
- **Never leave the impeccable hooks disabled** for design work — the PostToolUse
  detector is what catches cliché patterns on every UI edit.
- **Session isolation:** use `playwright-cli -s=authenticator-dashboard` so this
  project's browser session doesn't collide with other work.

## Install provenance & upkeep

Every target above is installed and verified on this machine (2026-10-12). Sources,
so a future session knows what to refresh and where it came from:

| Target | Source | Location | Update |
|---|---|---|---|
| ui-ux-pro-max + 6 companions | plugin `ui-ux-pro-max@ui-ux-pro-max-skill` | plugin cache | `claude plugin update ui-ux-pro-max@ui-ux-pro-max-skill` |
| awesome-design-md (74) | `VoltAgent/awesome-design-md` | `~/.claude/vendor/awesome-design-md` | `git -C … pull --ff-only` |
| skillui | npm `skillui` (Amaan) | on PATH | `npm i -g skillui` |
| playwright-cli | npm **`@playwright/cli`** (Microsoft) | on PATH | `npm i -g @playwright/cli@latest` |
| scroll-3d-animations | authored locally | `~/.claude/skills/` | hand-edit |
| threejs-parallax | `JudyZZ/threejs-parallax-skill` | `~/.claude/skills/` | re-clone |
| webgpu-threejs-tsl | `dgreenheck/webgpu-claude-skill` | `~/.claude/skills/` | re-clone |
| impeccable, taste family | pre-existing | `~/.claude/skills/` | — |

Gotchas worth remembering:

- The npm package named `playwright-cli` is Microsoft's **deprecated** old tool.
  The live one is **`@playwright/cli`**; install that, not the bare name.
- `playwright-cli install --skills` writes the skill to **`<cwd>/.claude/skills/`**,
  not the global dir. Run it from `~`, or move the result to `~/.claude/skills/`.
- ui-ux-pro-max's engine lives in the plugin cache, not the project. Its
  `${CLAUDE_PLUGIN_ROOT}` paths only resolve inside the plugin context — hence the
  `find` in rule 5.
- `dgreenheck/webgpu-claude-skill` ships **no LICENSE file** despite write-ups
  claiming MIT. Fine to use locally; don't redistribute it.

Health check — run to confirm the whole toolchain is intact:

```bash
for t in scroll-3d-animations threejs-parallax webgpu-threejs-tsl playwright-cli impeccable; do
  [ -f ~/.claude/skills/$t/SKILL.md ] && echo "OK   $t" || echo "MISS $t"
done
command -v skillui >/dev/null && echo "OK   skillui"
command -v playwright-cli >/dev/null && echo "OK   playwright-cli"
ls ~/.claude/vendor/awesome-design-md/design-md 2>/dev/null | wc -l   # expect 74
```
