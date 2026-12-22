---
name: hatch-pet
description: Create, repair, review, and package animated Codex pets from a concept, brand, or reference art. Use for local pets with eight-direction movement and 16 look directions.
---

# Hatch Pet

## Overview

New hatches produce version 3. A current run has four frames per animation, eight run directions and a 4×4 gaze grid. Resume or repair from that run’s saved originals, prompts and review decisions. When asked to regenerate artwork for a V1/V2 pet or an earlier experimental V3 run, explain that a new hatch is required. Use the existing art as an identity reference when requested and choose a new run directory and package folder. Preserve the original pet.

User-facing inputs are optional. If the user omits a pet name, infer one from the concept, brand, company, or reference filenames; if that is not possible, choose a short friendly name. If the user omits a description, infer one from the concept or references. If the user omits reference images, generate the base pet from text first, then use that base as the canonical reference for every animation row.

## Generation Delegation

Use `$imagegen` for all normal visual generation.

Before generating base art, row strips, or repair rows, load and follow the installed image generation skill:

```text
${CODEX_HOME:-$HOME/.codex}/skills/.system/imagegen/SKILL.md
```

Do not call the Image API, image CLI, or any other image-generation path. Set `transparent_background: true` on every native `image_gen` request, including grids and repairs. The tool reads this setting from its arguments. Preserve the exact returned file and tool metadata before conversion or extraction. The original must contain an encoded alpha channel, fully transparent background pixels, visible foreground, and canvas corners with alpha no higher than 16/255, allowing faint noise. Final atlas corners must have alpha 0. Do not remove a painted background, recolor edges, or add alpha locally. If a successful response is opaque, fails native-alpha validation, or has a visually observed painted background, preserve it and stop for user approval before another paid image request. Transparent margins can surround a painted panel, so passing the numerical alpha check does not replace visual background review. A returned image does not qualify for the no-image transport retry. If the native tool or its transparency argument is unavailable, stop and report the boundary.

When invoking `$imagegen`, pass the generated pet prompt as the authoritative visual spec. Pet prompts should stay concise, state-specific, sprite-production oriented, and grounded in the listed input images. Keep longer policy and QA rules in this skill and the deterministic review scripts rather than expanding them into every image prompt. Do not wrap prompts in the generic `$imagegen` shared prompt schema.

Use the bundled scripts for deterministic extraction, alignment, review and assembly. See the [animation rows](references/animation-rows.md), [package contract](references/codex-pet-contract.md) and [QA rubric](references/qa-rubric.md).

## Runtime Dependencies

Before running any bundled script, call `load_workspace_dependencies`. Set `PYTHON` to the exact Python executable path returned by that tool and use `"$PYTHON"` for every command below. The bundled runtime includes Pillow, which these scripts require. Do not use a bare system `python`; if workspace dependencies are unavailable, stop and report that the bundled runtime is required.

Set `SKILL_DIR` to the directory containing this `SKILL.md`. For a standard desktop installation, run this in the shell that runs the checks.

```bash
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/hatch-pet"
```

## Storage Controls

The built-in `$imagegen` path stores generated PNG bytes in the rollout that invokes it, even when it also writes a file under `${CODEX_HOME:-$HOME/.codex}/generated_images`. Deleting files later reduces filesystem use, but it does not shrink an already-written rollout. Keep image generation isolated and bounded:

- Use one lightweight generation worker per visual job. Do not batch multiple base/row jobs into the same worker.
- Workers must return only `selected_source=...` and `qa_note=...`; they must not include Markdown image previews, base64, or extra visual attachments in their final response.
- The parent must not open every generated PNG visually. Use worker QA for each job and inspect only the final contact sheet.
- Preserve the exact native output, an immutable copy under `originals/` before populating `decoded/`. Keep rejected and superseded originals as well; never overwrite them during a repair.

## Brand Discovery

If the user provides a brand, company, product, or prospect name rather than a concrete avatar description or reference image, run a lightweight discovery subagent before preparing the pet run. The discovery worker must use web search and prefer official sources such as the brand site, product pages, docs, about pages, press pages, or brand pages. Use reputable secondary sources only when official pages are too thin. Keep the search narrow: enough to extract visual and personality cues, not a market-research brief.

Skip discovery when the user already provides a concrete mascot/avatar description or reference images, unless the user explicitly asks for brand research.

Discovery worker responsibilities:

- search the web for 2-4 relevant sources, preferring official pages
- write an adaptive markdown brief rather than a rigid field dump
- cover identity/category, audience/use context, visual system, personality/tone, product/domain motifs, mascot translation cues, avoidances, and evidence/confidence
- mark mascot guidance that is inferred from sources as inference
- avoid copying logos, readable marks, UI screenshots, slogans, or text
- end with a compact `Generation handoff` section containing only `brand_name`, `brand_brief`, `avatar_seed`, `avoid`, and `brand_sources`
- do not generate images, prepare run folders, or edit unrelated files

Use this discovery worker prompt:

```text
Research a brand for hatch-pet mascot creation.

Brand/product/prospect: <brand name>
User context: <short user request>
Output file: <absolute path to brand-discovery.md>

Use web search. Prefer official brand, product, docs, about, press, or brand pages. Use reputable secondary sources only if official sources are too thin. Write an adaptive markdown brief to the output file. Headings may flex by brand, but the brief must cover:
- identity/category: canonical name, product type, what it does
- audience/use context: who it serves and where it appears
- visual system: palette, shapes, line quality, materials, typography feel, iconography, patterns
- personality/tone: emotional traits, energy, formality, playfulness
- product/domain motifs: objects, workflows, verbs, metaphors, environments
- mascot translation cues: candidate forms, signature traits, props, what must read at pet size
- avoidances: logos/text, trademark-sensitive elements, misleading cues, competitor confusion, poor mascot fits
- evidence/confidence: source URLs plus notes where evidence is weak or inferred

Do not copy logos, readable marks, UI screenshots, slogans, or text. Clearly label mascot guidance that is inferred rather than directly sourced.

End the brief with a `Generation handoff` section containing exactly:
- brand_name=<canonical brand/product name>
- brand_brief=<one sentence, max 45 words, covering palette/tone/domain motifs/personality>
- avatar_seed=<short mascot-safe visual idea, no logo copying>
- avoid=<short comma-separated list>
- brand_sources=<comma-separated source URLs>

Return exactly:
brand_discovery_file=<absolute output file path>
brand_name=<canonical brand/product name>
brand_brief=<same compact sentence from Generation handoff>
avatar_seed=<same short seed from Generation handoff>
avoid=<same short avoid list from Generation handoff>
brand_sources=<same comma-separated URLs from Generation handoff>
```

The parent should save the markdown brief before preparing the run, then pass it to `prepare_pet_run.py` as `--brand-discovery-file` together with `--brand-name`, `--brand-brief`, repeated `--brand-source`, and a concise `--pet-notes` value based on `avatar_seed` when the user did not provide a better avatar description. Keep the full brief for review; only the compact handoff fields should shape prompts. If web search is unavailable and the user gave only a bare brand name, ask for brand cues before generating.

## Pet-Safe Styles

Default style is `auto`: infer the pet's style from the user's prompt and references, then preserve that style across every row. If the user names a style, honor it. Supported style presets include `pixel`, `plush`, `clay`, `sticker`, `flat-vector`, `3d-toy`, `painterly`, `brand-inspired`, and `auto`.

Any style is acceptable when it remains pet-safe:

- compact whole-body silhouette readable inside a `192x208` cell
- consistent face, proportions, material, palette, and props across all rows
- native transparency with no painted background
- details large enough to read at pet size
- no text, labels, UI, or readable logos unless the user explicitly provides approved reference art and asks for them

Non-pixel styles are first-class. Plush, clay, sticker, vector, 3D toy, painterly mascot, ink, and brand-inspired looks should be accepted when they satisfy the atlas and readability constraints.

## Transparency And Effects

Pet rows are processed into transparent `192x208` cells. Every generated pixel outside the sprite must already be fully transparent; preserve genuine translucent sprite edges. Prefer pose, expression, and silhouette changes over decorative effects.

The deterministic raster pipeline validates original encoded alpha before converting or extracting pixels. It uses the encoded alpha instead of removing pixels by background color. Do not key a color, suppress spill, recolor edges, or infer alpha from background RGB. Hidden RGB under alpha zero is not visible artwork; judge suspected colored edges after correct alpha compositing.

Fully transparent pixels are allowed outside the sprite silhouette, in unused cells, and in intentional negative-space openings that are part of the pet's design, such as loops or holes in a ribbon body. Reject any generated or repaired cell with accidental 100%-transparent holes inside a filled body, including horizontal bands, seam rows, scanline-like gaps, sliced-tile boundaries, or "see-through" interior stripes. Inspect suspect cells on a high-contrast background or alpha mask before accepting them; ordinary atlas validation is not enough when the hole is inside the silhouette.

Allowed effects must satisfy all of these conditions:

- The effect is state-relevant and helps explain the animation.
- The effect is physically attached to, touching, or overlapping the pet silhouette, not floating nearby.
- The effect is inside the same frame slot as the pet and does not create a separate sprite component.
- The effect is opaque, hard-edged enough for clean extraction, and stays within the existing pet palette.
- The effect is small enough to remain readable at `192x208` without clutter.

Avoid these by default because they usually break alpha preservation or component extraction:

- wave marks, motion arcs, speed lines, action streaks, afterimages, blur, or smears
- detached stars, loose sparkles, floating punctuation, floating icons, falling tear drops, separated smoke clouds, or loose dust
- cast shadows, contact shadows, drop shadows, oval floor shadows, floor patches, landing marks, impact bursts, glow, halo, aura, or soft transparent effects
- text, labels, frame numbers, visible grids, guide marks, speech bubbles, thought bubbles, UI panels, code snippets, checkerboard transparency, white backgrounds, black backgrounds, or scenery
- stray pixels, disconnected outline bits, speckle/noise, cropped body parts, overlapping poses, or any pose that crosses into a neighboring frame slot

State-specific guidance:

- `idle`: keep this calm and low-distraction. Use only subtle breathing, a tiny blink, a slight head or body bob, a very small material sway, or another quiet persona-preserving motion. The loop must still contain visible micro-variation; do not accept four effectively identical frames. Do not show waving, walking, running, jumping, talking, working, reviewing, emotional reactions, large gestures, item interactions, or new props.
- `waving`: show the wave through paw, hand, wing, or limb pose only. Do not draw wave marks, motion arcs, lines, sparkles, symbols, or floating effects around the gesture.
- `jumping`: show vertical motion through body position only. Do not draw shadows, dust, landing marks, impact bursts, bounce pads, or floor cues.
- `failed`: tears, attached smoke puffs, or attached stars are allowed if they obey the allowed-effects rules; do not use red X marks, floating symbols, detached smoke, detached stars, or separate tear droplets.
- `waiting`: show that Codex needs approval, help, or user input through an expectant asking pose. Keep it distinct from ordinary idle and review.
- `running`: show active task work, processing, thinking, scanning, typing, or focused effort. Do not show literal foot-running, jogging, sprinting, treadmill motion, raised knees, long steps, pumping arms, directional travel, speed lines, dust clouds, floor shadows, motion trails, or detached motion effects.
- `review`: show focus through lean, blink, eyes, head tilt, or paw/hand position. Do not add magnifying glasses, papers, code, UI, punctuation, symbols, or other new props unless they already exist in the base pet identity.
- `running-right` and `running-left`: show directional drag movement through body, limb, and prop movement only. `running-right` must face and travel right; `running-left` must face and travel left. Their cadence must visibly alternate across the loop rather than repeating one nearly static stride. Do not draw speed lines, dust clouds, floor shadows, motion trails, or detached motion effects.

## Progress and repair budget

Keep the user informed as you prepare the pet, approve the base, review its poses and package it. Start a repair at the affected stage. Run up to three independent image jobs concurrently while ready work remains. The parent owns manifest updates, extraction, repair decisions, and final packaging; use lightweight workers for generation and independent visual review. Only the base may be prompt-only. Pass each job’s emitted native arguments and attachment order to the generation worker.

## Time Budget And Convergence

Aim to complete a normal pet run within 30 minutes while preserving every mandatory acceptance criterion. Treat this as a planning target and an incentive to maximize validated progress per minute, not as permission to weaken QA or package a failing pet.

At the start of the run, allocate an approximate budget:

- preparation: 2 minutes
- base image: 3 minutes
- standard rows: 10 minutes
- look directions: 8 minutes
- final QA and packaging: 5 minutes
- buffer: 2 minutes

Run independent generation jobs concurrently up to the worker limit, start deterministic checks as soon as each dependency is ready, and record actual stage plus repair time. Prefer character and prop constructions that naturally satisfy cell geometry, transparency, component connectivity, and direction semantics; identify likely conflicts such as open interior gaps, detached parts, thin connectors, asymmetric props, or ambiguous faces before row generation.

After every failed attempt:

1. Classify the failure as visual semantics, identity, source-edge geometry, component connectivity, extraction, native alpha, continuity, or final visual QA.
2. State the concrete evidence and the root condition the next action will change.
3. Use a deterministic correction for deterministic failures before regenerating imagery.
4. Regenerate only when the source visual is genuinely wrong, and preserve every property that already passed.
5. Compare the new result with the previous one. A repair counts as progress only when it reduces the number or severity of failures without breaking a previously passing gate.

If the same cause recurs twice, use the saved evidence to change strategy. For example, clarify the physical cue for a gaze repair, simplify the problematic movement, or correct a deterministic extraction issue. Recheck previously accepted artwork affected by the change.

Use elapsed-time checkpoints:

- At 15 minutes, verify the run is on pace and that the remaining dependency path is bounded.
- At 25 minutes, prioritize the shortest quality-preserving path through remaining blockers and avoid optional polish.
- At 30 minutes, continue only when the remaining work is clearly converging and bounded, such as final validation, one targeted repair, or packaging.
- Keep recording elapsed time, retries, validation failures, and QA cost throughout the run, but do not pause or stop solely because elapsed time crosses 45 or 60 minutes. Continue until the pet passes, the user cancels, or a genuine external blocker prevents further progress.

Never use the time target to skip blind direction QA, labeled semantics, continuity review, atlas validation, original-alpha validation, final visual QA, or any other acceptance criterion.

## Hatch and repair

Use the signed-in desktop ImageGen default for every V3 image, including repairs. For fresh and resumed jobs, use the arguments emitted by the current `pet_jobs.py request` command.

1. Run `prepare_pet_run.py --pet-notes "<concept>"` in a new run directory. Read the jobs and their dependencies in `imagegen-jobs.json`. When resuming a current-format run, use the saved job IDs, artifacts and review decisions. Follow the commands in this skill; older copies of the manifest's `workflow` text can name retired scripts. Check which outputs and reviews exist before making another image request.

2. Preserve and [check the native base](#preserve-and-check-each-original). Copy the approved base to its job output and `references/canonical-base.png`. Then generate three independent 1024×1024 panels, each with four action rows and four poses per row. Preserve each panel at the job’s original output path, including rejected panels needed for repair planning. Extract it with `pet_frames.py extract --run-dir RUN --image ORIGINAL --states STATE ...`, using the job's state order. Keep the accepted strips if a sibling fails.
3. Inspect the loops at pet size with `preview_pet.py --run-dir RUN`. For vertical and diagonal drags, check that the pet’s leading end points toward the corresponding screen edge or corner in the top-down view. Left and right use the side profile. Review the side run and both right-facing diagonals separately for changes to markings, props, and gait when mirrored. Write a JSON object mapping `running-left`, `up-left`, and `down-left` to `mirror` or `generate`. Pass it to `pet_jobs.py left-batch --run-dir RUN --decisions FILE`. If a job is returned, save its JSON, generate its requested left-facing strips, and extract its saved output with `pet_frames.py extract --run-dir RUN --job-file JOB`. The job supplies the source image and the ordered state names.
4. Check each failed strip against its source and correct extraction issues locally first. For a four-strip square, follow [Animation repairs](#animation-repairs). For an individual strip or a left-facing batch, use `pet_jobs.py repair --run-dir RUN --state STATE --reason "<observed defect>"` for each failed state. Extract and review each replacement. Renew mirror decisions when a source gait changes.
5. Build the standard atlas with `pet_frames.py compose --run-dir RUN --mirror-decisions FILE --standard-only --output RUN/final/standard.png`. Write `qa/look-mechanics.md` describing how this pet looks around. Request `look-grid` with `pet_jobs.py request --run-dir RUN --job look-grid`. Send the emitted prompt and attachments to desktop ImageGen together. The 4×4 grid contains 16 static poses, read left to right and top to bottom in clockwise 22.5° steps, starting at screen-up. Preserve the returned PNG at `originals/look-grid.png`.
6. Run `gaze_grid.py --run-dir RUN`. It extracts the foreground from each original-resolution tile and registers the poses against the approved idle. Check `qa/look-grid-extraction.json` for rejected headings. When the grid fits, run [gaze QA](#gaze-qa) on `final/spritesheet-extended.png`. Check the 16 headings in order at pet size using the [intermediate gaze review](#reviewing-intermediate-gaze-poses). A confirmed wrong-facing pose, ambiguous cardinal, clipped silhouette, or broken attachment requires repair.
7. Put only failed headings and their observed defects in a JSON object, for example `{"202.5": "Muzzle turns screen-right instead of slightly screen-left."}`. Run `pet_jobs.py gaze-repairs --run-dir RUN --failed FILE`. For each returned job, save its JSON and send the arguments from `pet_jobs.py request --run-dir RUN --job-file JOB`. Preserve each original at its job’s `output_path`, copy the selected repair to `decoded/look-repairs/LABEL.png` using the job’s `direction`, then rerun `gaze_grid.py --run-dir RUN`. Recheck replacements at pet size and in sequence. Unreplaced grid poses keep their size. If a later repair replaces a neighbor used to size an earlier repair, recheck both. Re-run gaze QA on the assembled result before packaging.
8. Compose the final sheet with `pet_frames.py compose --run-dir RUN --mirror-decisions FILE --gaze-atlas RUN/final/spritesheet-extended.png --output FINAL.png --webp-output FINAL.webp`. Validate it with `validate_atlas.py FINAL.webp --require-v3`. Run `preview_pet.py --run-dir RUN --atlas FINAL.webp` and inspect all loops, all eight headings, the idle-to-jump landing, and all 16 look poses. After approval, run `package_pet.py --run-dir RUN --atlas FINAL.webp --destination PET_FOLDER` with a fresh local pet folder. This publishes the exact approved WebP and its V3 manifest.

### Animation repairs

Record the square’s failed states and their observed defects in a JSON object. Run `pet_jobs.py animation-repairs --run-dir RUN --batch JOB_ID --failed FILE` to plan one repair per failed strip. Keep the passing strips. Add `--shared-background "<observed backdrop>"` only when the same background makes all four strips unusable. Confirm it on the original image. Four extraction errors alone can have different causes.

Send each returned job through `pet_jobs.py request --run-dir RUN --job-file FILE` after any required background-repair approval. The planner saves the one square retry as `qa/JOB_ID-background-retry.json`. On resume, check the worker or receipt. Use the returned image if available and send the saved job only if it was never dispatched. Save the replacement at its own output path. Extract and review it with the same checks, then pass its job ID and current failed states to `animation-repairs`. From then on, extract and review only the repaired strips, even if all four needed repair.

### Reviewing intermediate gaze poses

Compare the previous, current, and next gaze poses at pet size, including the turn from 337.5° back to 0°. If the gaze progresses in the intended direction and the body stays planted, record a warning for a weak tilt or uneven head turn. A head can hold its angle for one step and turn farther on the next.

Fail a visible body jump. Name the heading and the landmark that jumps, such as a planted paw changing position, the stance suddenly narrowing, or the torso shifting in position or scale. A turning head can hide a paw or reveal more of one flank. When a body jump is the only reason for a repair, have the parent reviewer check the named transition against the ground contacts and torso at pet size. If only the head turn is uneven, record a warning. Repair the pose responsible for a confirmed jump. A visible reversal, wrong quadrant, ambiguous cardinal, clipping, or broken attachment still requires repair.

## Preserve and check each original

Save each exact native return before accepting or rejecting it. Use an immutable attempt path separate from the job’s output. This works for base jobs, panels and individual repairs.

```bash
RUN_DIR=/absolute/path/to/run
JOB_ID=<job-id>
SOURCE=/absolute/path/to/native-output.png
mkdir -p "$RUN_DIR/originals/$JOB_ID"
ORIGINAL_DIR=$(mktemp -d "$RUN_DIR/originals/$JOB_ID/attempt-XXXXXX")
ORIGINAL="$ORIGINAL_DIR/$(basename "$SOURCE")"
cp "$SOURCE" "$ORIGINAL"
"$PYTHON" - "$SKILL_DIR" "$ORIGINAL" <<'PY_ALPHA'
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(sys.argv[1]) / "scripts"))
from extract_strip_frames import load_native_alpha_image

source = Path(sys.argv[2])
with Image.open(source) as image:
    load_native_alpha_image(image, source)
PY_ALPHA
```

For a panel or repair whose job specifies an `originals/` output, preserve the native return at that exact path even if its background fails. The repair planner reads it there. Keep the attempt copy and its recorded rejection. For the base, copy to `decoded/base.png` and `references/canonical-base.png` only after alpha and visual checks pass. Promote individual strips or headings to accepted artwork only after their own checks. Use the emitted job JSON for each repair. Record completion after that output passes its stage checks. If desktop ImageGen returns a transport error with no image, retry the same job once with its original arguments. Preserve uncertain attempts and check for a return before dispatching again.

## Gaze mechanics

Write `qa/look-mechanics.md` from the approved pet. Describe which landmarks lead the gaze, which stay planted, and how any prop moves or stays attached. Use viewer coordinates throughout. For example, up is 000°, right is 090°, down is 180° and left is 270°. Neutral has its own cell. Inspect the entire cycle, including the transition back to 000°.

### Direction Acceptance Policy

Apply the [intermediate gaze review](#reviewing-intermediate-gaze-poses) to the ordered loop, including repair rechecks. Include those criteria in the instructions for labeled and final visual reviewers.

Judge the completed 16-pose loop as an animation family. Cardinals must match their single axis exactly. Intermediate directions should preserve the intended axes, but isolated blind-review uncertainty is evidence for labeled loop review rather than an automatic regeneration trigger.

For a hard failure, repair the affected heading in the grid.

- a cardinal anchor is wrong or ambiguous: `000` up, `090` screen-right, `180` down, or `270` screen-left
- a blind cardinal classification contradicts or cannot confirm `000` up, `090` screen-right, `180` down, or `270` screen-left
- labeled normal-size review confirms that an intermediate pose points into the wrong principal quadrant, reverses the loop, or loses a required axis badly enough to read as a different direction
- the ordered loop visibly reverses, backtracks, crosses into the wrong principal quadrant, or contains a conspicuous snap, identity change, scale pop, registration jump, or broken prop attachment
- the source or atlas has a deterministic structural failure, or visual review confirms clipping, an accidental transparent interior hole, a seam band, replacement eyes, or a materially broken sprite
- whole-sprite rotation, deformation, or eye mechanics visibly break the pet's identity or make the motion feel incoherent

Review warnings do not require regeneration by themselves:

- an intermediate pose is similar to a neighbor, a diagonal cue is subtle, or the pet uses less body movement than the ideal mechanics plan
- blind reviewers disagree, return `ambiguous`, or produce an opposite-sign majority for an intermediate direction, provided labeled normal-size review confirms the intended direction and the ordered loop remains coherent
- continuity metrics report a diff, center, area, or alpha-hole candidate without a visible snap, pop, seam, or broken silhouette in the QA sheet or animation loop

Before accepting the gaze atlas, create a focused direction QA sheet showing the neutral/rest frame next to all 16 look cells, labeled by degree and expected direction, at approximately the in-app display size. Run the adjacent continuity measurement separately and treat its findings as motion-review evidence, not automatic direction failures.

Perform an explicit semantic review for every direction and record `pass`, `warning`, or `fail`, plus separate visible evidence for its horizontal and vertical axes. A warning may accept blind-review uncertainty for an intermediate pose when labeled normal-size review confirms the intended axes and the ordered loop remains coherent. It may not waive a wrong or ambiguous cardinal, a labeled wrong-quadrant pose, or a visible reversal. For a failed heading, generate a pose repair and rerun registration before reviewing it at pet size.

## Gaze QA

Use the registered 11-row intermediate for these checks. It contains all 16 gaze poses laid out in reading order.

```bash
GAZE_ATLAS="$RUN_DIR/final/spritesheet-extended.png"
"$PYTHON" "$SKILL_DIR/scripts/make_contact_sheet.py" \
  "$GAZE_ATLAS" --sprite-version 3 --output "$RUN_DIR/qa/contact-sheet-extended.png"
```

Create the focused direction QA sheet:

```bash
"$PYTHON" "$SKILL_DIR/scripts/make_direction_qa_sheet.py" \
  "$GAZE_ATLAS" \
  --output "$RUN_DIR/qa/look-directions.png"
```

Create the blind horizontal-and-vertical axis challenge and keep its answer key away from the visual QA worker:

```bash
"$PYTHON" "$SKILL_DIR/scripts/make_direction_blind_qa_sheet.py" \
  "$GAZE_ATLAS" \
  --output "$RUN_DIR/qa/direction-blind-pairs.png" \
  --answer-key "$RUN_DIR/qa/direction-blind-answer-key.json"
```

Give three fresh isolated workers only `qa/direction-blind-pairs.png`. Each row states whether to classify the horizontal or vertical axis. Every worker must classify A and B as `screen-left`, `screen-right`, `up`, `down`, or `ambiguous` as appropriate, without seeing degree labels, expected directions, the labeled direction sheet, the answer key, or another worker's verdicts. Have each worker return a JSON object with one entry per pair, using the IDs `horizontal-1` through `horizontal-7` and `vertical-1` through `vertical-7`. This example shows the format for one pair. Each worker supplies its own judgments for all 14.

```json
{
  "pairs": [
    {
      "pair": "horizontal-1",
      "A": "screen-left",
      "B": "screen-right",
      "reason": "A’s muzzle points left and B’s points right."
    }
  ]
}
```

Save each worker’s verdict separately, then combine them by strict per-cell majority:

```bash
"$PYTHON" "$SKILL_DIR/scripts/combine_direction_blind_verdicts.py" \
  --verdicts "$RUN_DIR/qa/direction-blind-verdicts-1.json" \
  --verdicts "$RUN_DIR/qa/direction-blind-verdicts-2.json" \
  --verdicts "$RUN_DIR/qa/direction-blind-verdicts-3.json" \
  --json-out "$RUN_DIR/qa/direction-blind-verdicts.json"
```

Apply the hidden answer key only to the consensus verdict:

```bash
"$PYTHON" "$SKILL_DIR/scripts/validate_direction_blind_verdicts.py" \
  --answer-key "$RUN_DIR/qa/direction-blind-answer-key.json" \
  --verdicts "$RUN_DIR/qa/direction-blind-verdicts.json" \
  --json-out "$RUN_DIR/qa/direction-blind-validation.json"
```

The hidden answer key contains seven horizontal pairs and seven vertical pairs. The cardinal pairs (`000` vs `180` and `090` vs `270`) are hard gates: a mismatch or ambiguous majority keeps validation at `ok: false`. All intermediate pairs are review gates: mismatches, same-direction votes, and ambiguous majorities are preserved as warnings while validation remains `ok: true`. The blind pass is mandatory, but intermediate warnings are resolved by labeled normal-size loop review instead of repeated regeneration by default.

### Blind Review Severity Resolution

After receiving a blind or final visual QA `pass`/`fail` result:

1. If it passes, continue immediately.
2. If it fails, inspect the worker's semantic reasons, repair note, labeled direction sheet, `qa/direction-semantics.json`, and `qa/look-continuity.json` before regenerating anything.
3. Classify the failure as `major` or `minor`:
   - `major`: wrong or ambiguous cardinal; labeled normal-size review confirms a wrong principal quadrant or visible reversal; conspicuous snap, scale pop, identity change, broken attachment, clipping, interior seam/hole, or deterministic validation failure.
   - `minor`: exact pupil or nose placement differs from the numerical ideal; a near-vertical horizontal cue is subtle; isolated reviewers disagree or return `ambiguous`; an intermediate blind majority conflicts but the labeled ordered loop still reads correctly; continuity metrics warn without a visible defect.
4. Major failures require repair. Minor failures may be overridden and the installation pipeline continues.
5. Record every override in `qa/blind-review-resolution.json` with `decision: "accept"`, `severity: "minor"`, the failed checks, the labeled/continuity evidence that makes them acceptable, and `reviewed_by: "parent"` or `"user"`. Never override a major failure.

An override is a deliberate visual judgment, not a way to silence missing evidence. The blind sheet, consensus verdicts, validation output, labeled semantics, continuity report, and resolution file all remain in the final QA artifacts.

Measure adjacent direction continuity:

```bash
"$PYTHON" "$SKILL_DIR/scripts/measure_direction_continuity.py" \
  "$GAZE_ATLAS" \
  --json-out "$RUN_DIR/qa/look-continuity.json"
```

Visually QA `qa/contact-sheet-extended.png`, `qa/look-directions.png`, and `qa/look-continuity.json` before accepting. Inspect the 16 normal-size look cells as an ordered loop, not only as isolated stills. For every direction label, compare the expected direction to the visible gaze/body direction and record `pass`, `warning`, or `fail` in `qa/direction-semantics.json`. Reject only the hard failures in the Direction Acceptance Policy. Record subtler semantic or metric concerns as warnings and accept them when the loop remains cohesive, readable, identity-preserving, and visually pleasing at normal pet size.

If a blind or final visual QA worker returns `fail`, apply Blind Review Severity Resolution before queuing a repair. Continue packaging when the failure is minor and `qa/blind-review-resolution.json` records the accepted override.

## Final review and handoff

Review the encoded 17-row WebP at pet size, including all eight run headings, the jump landing, loop timing, and the 16 gaze poses. A new local package belongs in `${CODEX_HOME:-$HOME/.codex}/pets/<pet-id>/`. The packager requires a fresh destination. On repair, install the approved output in a new folder and leave the original available.

Retain the native originals, job manifest, look mechanics, mirror decisions and reviewed frames needed to resume. Record the final validation, visual review and output paths in the run summary, along with any unresolved issue, generation calls and repairs. Return the package and preview paths.
