---
name: dse-post-trade-debrief
description: Objective post-mortem for a closed DSE trade. Deterministically computes execution slippage, a behavioral discipline rating against the stated invalidation trigger, and performance attribution against the sector and index. Refuses to be treated as a live grading tool for a trade that has not actually closed.
version: "1.1.0"
tags: ["dse", "trading", "post-trade", "debrief", "slippage", "attribution", "discipline"]
---

# DSE Post-Trade Debrief (Skill 6 of 6)

> **Governing principle:** The lesson is not "did you make money," it is "did the process work." A profitable trade with no discipline and a losing trade with perfect discipline are different debriefs, and this skill is built to tell them apart — but only for a trade that has actually closed.

**Document status.** v1.1.1, 2026-09-29. Verified by executing `scripts/debrief_analyzer.py` against the 5 Skill-6 fixtures and 12+ probe inputs. v1.1.1 reflects plan 0020 Phase 1, which made trade closure a top-level `status` gate and withholds `pnl`, `execution_quality`, `attribution` and `outcome_classification` (all `null`) unless the trade is genuinely closed (G1). This is a **behaviour change**: this script previously had no top-level `status` on success and always computed those four blocks.

**Critical, verified defect this revision exists to flag:** `skill6_still_open.json` — a trade the bundle itself marks not yet closed (`close_date: ""`, `invalidation.trigger_fired: false`) — still produces a full P&L and execution-quality block, computed by treating `exit_actual_bdt: 0` as a real closing price of **zero BDT**. The result: a fabricated **−100.4% loss** and a **10,100 bps "COSTLY" execution grade** for a position that is simply still open. See §3.3, G1. This is the single most consequential gap in the whole skill package. Never surface `pnl` or `execution_quality` when `discipline_rating == "STILL_OPEN"`.

---

## 0. Runtime invariants

1. **`STILL_OPEN` invalidates `pnl` and `execution_quality`, not just `attribution`.** The script has no guard for an unclosed trade; it computes every number regardless. The AI layer is the only guard that exists (§3.3, G1).
2. **This script raises on some bad data and coerces the rest.** `direction` outside `LONG`/`SHORT` and `qty <= 0` are explicit, caught errors. Everything else numeric goes through `_f()` and defaults to `0.0` on `null` or a bad string — no crash, no warning.
3. **The session-counting calendar is hand-rolled and approximate.** `dse_sessions_between()` assumes exactly 5 trading sessions per 7-calendar-day week and does not know about holidays. It is close, not exact (§3.3, G3).
4. **Debrief only.** No new recommendation, no re-opened thesis, no compliance check. Skills 1 to 5 already ran while the trade was live.
5. **Tighten, never loosen.** The AI layer may add caveats about data quality. It may not alter `discipline_rating`, `attribution`, or `outcome_classification`.

---

## 1. Capabilities & Triggers

**Invoke** once a position fully closes (`close_date` populated, `exit_actual_bdt` a real fill); **never** on an open position, even to "check progress."

**Trigger phrases:** "Debrief my BEXIMCO trade", "How did that RENATA trade go?", "Was I disciplined on that exit?", "Grade my last 5 closed trades."

Missing any field in `trade`, `invalidation` or `context` returns `{"status": "ERROR", "reasons": ["MISSING_FIELDS:<section.field,...>"]}` — this one, unlike Skill 4, does return every missing field as a comma-joined list. `direction` outside `LONG`/`SHORT`, or `qty <= 0`, each return a distinct `ERROR`.

---

## 2. Input Contract

```json
{
  "trade": {
    "ticker": "SQURPHARMA", "direction": "LONG", "qty": 100,
    "open_date": "2026-08-12", "close_date": "2026-09-18",
    "entry_planned_bdt": 218.00, "entry_actual_bdt": 219.50,
    "exit_planned_bdt": 238.00, "exit_actual_bdt": 235.00,
    "broker_commission_pct": 0.004
  },
  "invalidation": {
    "expected_trigger": "Daily close < 209 BDT",
    "trigger_fired": true, "trigger_fired_on_date": "2026-09-15",
    "exited_on_trigger": true
  },
  "context": {
    "open_close_index_bdt": [2400.0, 2530.0],
    "open_close_sector_bdt": {"Pharmaceuticals": [120.0, 130.5]},
    "stop_loss_bdt": 209.00, "target_price_bdt": 238.00
  }
}
```

| Section.field | Type | Required | Handling |
|---------------|------|----------|----------|
| `trade.direction` | string | yes | Must upper-case to `LONG` or `SHORT`, else `ERROR`. Sign flips every return calculation. |
| `trade.qty` | integer | yes | Must be `> 0`, else `ERROR`. |
| `trade.open_date` / `close_date` | string `YYYY-MM-DD` | yes (keys must exist) | An **empty string** for `close_date` is accepted as present (the required-field check is presence, not non-empty) and is treated as "trade not closed" only insofar as `dse_sessions_between()` then fails to parse and returns `None` — it does **not** by itself prevent `pnl`/`execution_quality` from being computed (§3.3, G1). |
| `trade.entry_planned_bdt` / `entry_actual_bdt` / `exit_planned_bdt` / `exit_actual_bdt` | number | yes (presence) | Coerced via `_f()`. `exit_actual_bdt: 0` (the "not yet exited" placeholder some feeds use) is indistinguishable from an actual zero-price fill. |
| `trade.broker_commission_pct` | number | optional | Default `0.004` (0.4%) if absent. A value like `0.4` (meant as "0.4%" but expressed as a fraction of 1, not 100) is applied as **40%** commission with only a soft `DATA_QUALITY_FLAG` above 2% — it is not rejected. |
| `invalidation.trigger_fired`, `exited_on_trigger` | boolean | yes (presence) | Same JSON-boolean caution as other skills. |
| `invalidation.trigger_fired_on_date` | string | optional | Needed to compute `exit_lag_sessions`; without it, `lag_sessions` stays `None` even if `trigger_fired` is `true`. |
| `context.open_close_index_bdt` | `[open, close]` | yes (presence) | A 2-element array. Missing or malformed defaults to `[0.0, 0.0]`, giving `index_return_pct: 0.0` silently. |
| `context.open_close_sector_bdt` | object of `{sector: [open, close]}` | yes (presence) | The script takes the **first** entry in the dict whose `open` is a positive number and stops looking — with more than one sector key, dict ordering (insertion order in Python 3.7+) decides which one is used, silently. |
| `context.stop_loss_bdt`, `target_price_bdt` | number | yes (presence) | Used only for the no-trigger discipline heuristic (§3.1) and the `EXIT_PREMATURE` lesson. |

---

## 3. Deterministic Pre-Execution

```bash
python3 .agents/skills/dse-post-trade-debrief/scripts/debrief_analyzer.py --input debrief.json
cat debrief.json | python3 .agents/skills/dse-post-trade-debrief/scripts/debrief_analyzer.py
```

Stdlib only: `argparse`, `json`, `sys`, `datetime`.

### 3.1 The three sub-analyses exactly as implemented

**A. Execution quality.** `entry_bps = (entry_actual − entry_planned) / entry_planned × 10000`; `exit_bps` the mirror on the exit leg. `round_trip_slippage_bps = entry_bps − exit_bps` (a positive number is adverse regardless of direction, by construction). Graded `TIGHT` (`|bps| <= 30`), `NORMAL` (`<= 100`), else `COSTLY`.

**B. Discipline rating.** Computed only from `trigger_fired`, `exited_on_trigger`, session counts, and — when no trigger fired — a heuristic against `stop_loss_bdt`/`target_price_bdt`:

| `discipline_rating` | Condition |
|----------------------|-----------|
| `STILL_OPEN` | `close_date` empty/unparseable, **or** `trigger_fired` true but no usable dates to compute a lag |
| `EXEMPLARY` | trigger fired, exited on it, lag `<= 1` session |
| `TIMELY` | lag `<= 2` sessions |
| `LATE` | lag `<= 5` sessions |
| `HOPELESS` | lag `> 5` sessions, **or** trigger fired but `exited_on_trigger` is `false` (held through it) |
| `TARGET_HIT` | no trigger fired, `exit_actual_bdt >= target_price_bdt × 0.99` |
| `PREEMPTIVE_STOP` | no trigger fired, `exit_actual_bdt <= stop_loss_bdt × 1.02` |
| `OVERHOLD` | no trigger fired, exit is between those bands, `held_sessions > 20`, and net P&L is negative |
| `PREEMPTIVE_TRIM` | no trigger fired, none of the above (the residual bucket — includes clean, disciplined early exits **and** unexplained ones alike) |

`exit_lag_sessions` and `held_sessions` come from a hand-rolled Sunday–Thursday session counter (§3.3, G3), not a real DSE trading calendar.

**C. Attribution.** `trade_return_pct = (exit − entry)/entry × 100 × direction_sign`. `sector_return_pct` and `index_return_pct` from `context`. `excess_vs_sector = trade − sector`; `excess_vs_index = trade − index`.

| `attribution` | Condition |
|---------------|-----------|
| `INDEX_ONLY_ATTRIBUTION` | no usable sector entry found in `open_close_sector_bdt` |
| `ALPHA_DRIVEN` | `excess_vs_sector >= 1.5` **and** `excess_vs_index >= 1.0` |
| `UNDERPERFORMER` | `excess_vs_sector <= -1.5` **and** `excess_vs_index <= -1.0` |
| `BETA_RIDE` | trade and sector both positive, `|excess_vs_sector| <= 1.5` |
| `ALPHA_COUNTER_SECTOR` | trade positive, sector negative, `excess_vs_sector >= 1.5` |
| `MIXED` | everything else — including most real-world cases where sector and index point different directions relative to the trade |

**Outcome classification** layers on top: `net_pnl_pct > 1.0` gives `WIN_BY_ALPHA` (if attribution is `ALPHA_DRIVEN`/`ALPHA_COUNTER_SECTOR`), `WIN_BY_BETA` (if `BETA_RIDE`), else `WIN_MIXED`; `net_pnl_pct < -1.0` gives `LOSS_BY_UNDERPERFORMANCE` (if `UNDERPERFORMER`) else `LOSS_BY_DRAWDOWN`; otherwise `BREAKEVEN`.

**Lessons** are template strings keyed off `discipline_rating`, plus independent checks for a premature exit versus target and a costly execution grade. They are not free text; they are drawn from a fixed set (§3.2 shows the actual strings).

### 3.2 Envelope

Top-level keys: `status`, `ticker`, `open_date`, `close_date`, `direction`, `qty`, `trade_is_closed`, `execution_quality`, `pnl`, `invalidations`, `attribution`, `lessons`, `outcome_classification`, `flags`, `disclaimers`.

`status` is the single flat gate a consumer should branch on: `OK` (the trade is closed and the numbers below are real), `STILL_OPEN` (no `close_date`), or `DATA_QUALITY_FLAG` (a `close_date` is present but `exit_actual_bdt <= 0`, so there is no usable exit fill). On either non-`OK` status, `execution_quality`, `pnl`, `attribution` and `outcome_classification` are all `null` — withheld rather than computed from a placeholder, because a null is honest and a fabricated number is not.

Real, complete output for `fixtures/skill6_still_open.json` — presented in full because it is the case that must never reach a user dressed as a finding:

```json
{
  "status": "STILL_OPEN", "ticker": "OPEN", "open_date": "2026-09-15", "close_date": null,
  "direction": "LONG", "qty": 100, "trade_is_closed": false,
  "execution_quality": null, "pnl": null, "attribution": null,
  "invalidations": {"trigger_fired": false, "exit_lag_sessions": null, "held_sessions": null, "discipline_rating": "STILL_OPEN"},
  "lessons": ["STILL_OPEN: trade not closed; debrief is provisional."],
  "outcome_classification": null,
  "flags": ["DATA_QUALITY_FLAG: entry_actual or exit_actual <= 0."]
}
```

`fixtures/skill6_closed_at_zero.json` is the adjacent case and is *not* the same fact: a `close_date` is recorded, but `exit_actual_bdt: 0` is not a fill price this script will grade.

```json
{
  "status": "DATA_QUALITY_FLAG", "ticker": "ZSTOCK", "close_date": "2026-09-28", "trade_is_closed": false,
  "execution_quality": null, "pnl": null, "attribution": null, "outcome_classification": null,
  "invalidations": {"trigger_fired": true, "exited_on_trigger": true, "exit_lag_sessions": 0, "held_sessions": 63, "discipline_rating": "DATA_QUALITY_FLAG"},
  "lessons": ["EXIT_FILL_UNUSABLE: close_date is set but exit_actual_bdt <= 0. No P&L, slippage or attribution can be computed for this call."],
  "flags": ["DATA_QUALITY_FLAG: entry_actual or exit_actual <= 0.", "DATA_QUALITY_FLAG: close_date is set but exit_actual_bdt <= 0. No usable exit fill, so no P&L, slippage or attribution is computed."]
}
```

Contrast with real, meaningful output for `fixtures/skill6_disciplined_long.json` (`status: "OK"`, `trade_is_closed: true`):

```json
{
  "execution_quality": {"entry_slippage_bps": 68.81, "exit_slippage_bps": -126.05, "round_trip_slippage_bps": 194.86, "round_trip_slippage_grade": "COSTLY"},
  "pnl": {"gross_pnl_bdt": 1550.0, "commission_bdt": 181.8, "net_pnl_bdt": 1368.2, "net_pnl_pct": 6.23},
  "invalidations": {"trigger_fired": true, "trigger_fired_on_date": "2026-09-15", "exited_on_trigger": true, "exit_lag_sessions": 2, "held_sessions": 26, "discipline_rating": "TIMELY"},
  "attribution": {"trade_return_pct": 7.06, "sector_label": "Pharmaceuticals", "sector_return_pct": 8.75, "index_return_pct": 5.42, "excess_vs_sector_pct": -1.69, "excess_vs_index_pct": 1.64, "attribution": "MIXED", "rationale": "Mixed signals: sector 8.75%, index 5.42%, trade 7.06%."},
  "lessons": ["DISCIPLINE_OK: exited on the trigger pattern within 2 sessions.", "EXEC_COSTLY: round-trip slippage 195 bps. Re-quote on next trade."],
  "outcome_classification": "WIN_MIXED"
}
```

Here, `TIMELY` discipline and a `COSTLY` execution grade coexist in the same trade — a good process decision and a poor fill are independent findings, not opposites.

Error envelope: `{"status": "ERROR", "reasons": ["MISSING_FIELDS:trade.qty,invalidation.trigger_fired,..." or "DIRECTION_INVALID: ..." or "QTY_INVALID: must be > 0" or "PARSE_ERROR: ..."]}`.

### 3.3 Gap register (verified 2026-09-28)

A row marked **Closed by plan 0020** was a live defect in the script itself, fixed at the source; its compensating control is retained as redundant defence-in-depth rather than as the only defence. The remaining rows are script behaviours that are still open.

| ID | Verified behaviour | Failure mode | Compensating control |
|----|--------------------|--------------|----------------------|
| **G1** | **Closed by plan 0020 (Phase 1, 2026-09-29).** *Previously:* an unclosed trade (`close_date: ""`, `exit_actual_bdt: 0`) was not special-cased. `pnl`, `execution_quality` and `attribution` were all computed anyway, treating the placeholder `0` as a real fill price — a −100.4% loss, a 10,100 bps `COSTLY` grade, an `UNDERPERFORMER` attribution and a `LOSS_BY_UNDERPERFORMANCE` outcome for a position nobody had sold. Only `discipline_rating` reported the truth. *Now:* closure is a top-level gate. A trade counts as closed only when `close_date` is populated **and** `exit_actual_bdt > 0`; otherwise `execution_quality`, `pnl`, `attribution` and `outcome_classification` are `null`, and a top-level `status` (`STILL_OPEN` for an empty date, `DATA_QUALITY_FLAG` for a date with an unusable fill) is the one flat field to branch on. The `lessons` checks that read those numbers degrade to no-ops rather than crashing. | *(historical)* A fabricated, large negative return and a "costly execution" grade could be narrated for an open position. This was the single highest-severity finding in the package. | **Now redundant defence-in-depth:** the script cannot emit a fabricated P&L for an unclosed trade, so the AI layer no longer has to discard `pnl`/`execution_quality` itself. It should still branch on `status` first and refuse to narrate any number from a non-`OK` envelope. |
| G2 | `broker_commission_pct: 0.4` (a unit mistake — 0.4 meant as "0.4%" but read as a fraction) applies a 40% round-trip commission with only a non-blocking `DATA_QUALITY_FLAG` above 2%. | A unit error silently manufactures a large fictitious loss. | Sanity-check `broker_commission_pct` is within a realistic band (roughly 0.001–0.01) before trusting `net_pnl_bdt`/`net_pnl_pct`; disclose the flag if present. |
| G3 | `dse_sessions_between()` assumes a fixed 5-sessions-per-7-days pattern with no holiday calendar (the same limitation noted for settlement elsewhere). | `exit_lag_sessions` and `held_sessions` can be off by the number of holidays in the window, which shifts `discipline_rating` at the boundaries (1 vs 2, 2 vs 5). | Treat a lag or hold count within 1–2 sessions of a rating boundary as provisional; state the raw dates alongside the computed count. |
| G4 | With more than one key in `open_close_sector_bdt`, the script uses the first entry (by dict/insertion order) with a positive open value and ignores the rest — there is no way from the envelope alone to tell whether a "wrong" sector was picked. | A mis-ordered or duplicate-keyed bundle can attribute a trade against the wrong sector benchmark without any error. | Confirm the bundle supplies exactly one sector entry per debrief call; if more than one is ever present, verify `sector_label` in the response matches the intended sector before citing `sector_return_pct`. |
| G5 | `PREEMPTIVE_TRIM` is the residual bucket whenever no trigger fired and the exit is not close to either stop or target and the position was not held long with a loss. It covers genuinely disciplined early exits and unexplained ones identically. | "Preemptive trim" reads as praise; it may just mean the heuristic ran out of more specific buckets. | Do not narrate `PREEMPTIVE_TRIM` as necessarily good discipline; state the exit price relative to stop and target and let that speak for itself. |
| G6 | `MISSING_FIELDS` here does report every missing field as a joined list (unlike Skill 4), but only for the three top-level sections' declared field lists — an unexpected structural error (e.g. `open_close_sector_bdt` not a dict) is not itself validated and can produce a downstream `AttributeError`-class crash instead of a clean `MISSING_FIELDS`. | An inconsistency in error granularity across the six skills. | Do not assume a clean JSON error envelope on every malformed bundle; treat any non-zero exit or unparseable stdout as blocked, exactly as in every other skill. |

---

## 4. Reasoning Rubric (AI layer, post-script)

1. **Validate transport** (exit 0, JSON parses) and read `status`. `OK` is the success signal; `STILL_OPEN` and `DATA_QUALITY_FLAG` are successful *calls* that carry no debrief numbers; `ERROR` carries `reasons` instead and none of the analysis blocks.
2. **Check `status` first, before reading anything else.** If it is not `OK`, stop: report only that the trade is open (`STILL_OPEN`) or that the exit fill is unreadable (`DATA_QUALITY_FLAG`), and that no debrief numbers are meaningful yet. `pnl`, `execution_quality`, `attribution` and `outcome_classification` will be `null` — do not narrate around them, and do not fall back to reading `exit_actual_bdt` yourself (G1).
3. **Report discipline and execution as separate axes.** A `TIMELY`/`EXEMPLARY` rating with a `COSTLY` grade is "good process, bad fill" — say both, do not let one soften the other.
4. **Report attribution with the sector actually used** (`sector_label`), and flag if the bundle carried more than one sector key (G4).
5. **Sanity-check `broker_commission_pct` and any lag/hold count near a rating boundary** (G2, G3) before treating the numbers as final.
6. **Quote `lessons` verbatim**; they are the fixed output vocabulary, not free interpretation.
7. **State scope:** this trade's process and numbers only. No new recommendation, no re-scored thesis.

---

## 5. High-Trust Output Protocol

- **Known facts:** every field in `execution_quality`, `pnl`, `invalidations`, `attribution` — **conditional on `status == "OK"`** (step 2 above). On any other non-error status those blocks are `null` by construction, not by omission.
- **Working assumptions (label them):** `entry_actual_bdt`/`exit_actual_bdt` are true fills, not planned or partial fills; `open_close_sector_bdt` correctly represents the trade's sector; `broker_commission_pct` is round-trip, not per-leg.
- **Invalidates the result:** a restated fill price, a corrected close date, a different sector classification, a commission schedule change.
- **Missing information (state it):** whether the invalidation trigger, once fired, was itself checked against a settled position (a trader may have wanted to exit on trigger day but been blocked by T+2/T+3 — this skill has no visibility into that and would simply record it as a discipline lapse).

---

## 6. DSE Market Microstructure Notes for the Debrief

Dated 2026-09-28; verify against current notices before quoting.

- **A "late" exit may not be a discipline failure at all.** If the invalidation trigger fired while the holding was still unsettled (T+2 for A/B/N, T+3 for Z; Skill 1 §6.2), the trader could not have exited on the trigger date even with perfect discipline. `exit_lag_sessions` cannot distinguish "hesitated" from "was legally blocked from selling." Cross-reference Skill 5's settlement history for the position before calling a `LATE`/`HOPELESS` rating a behavioral failure.
- **Slippage on DSE is shaped by the order book at the band, not just by speed.** A `COSTLY` grade near a circuit lock (Skill 1 §6.1) reflects a structurally thin book, not necessarily poor order placement.
- **The session counter is a convenience, not a calendar.** DSE closes Friday–Saturday and for holidays (including the multi-day Eid closures); the hand-rolled counter in this script accounts only for the weekly pattern.
- **No naked shorting.** Every debriefed trade here is a long; `direction: "SHORT"` is accepted by validation but describes something not legally available on DSE as a retail strategy — treat a `SHORT` bundle as a data anomaly to confirm, not a normal case.

---

## 7. Institutional Narrative Exemplar

Real fixture: `skill6_still_open.json`. This exemplar exists to demonstrate the correct handling of G1.

**Before (naive LLM summary; do not emit — this is the exact failure this skill package must never produce):**

> Tough one: your OPEN position lost 100.4% (−5,070 BDT net), and execution was costly at over 10,000 bps of slippage. The trade is classified as still open, but the numbers show a clear underperformer versus the Bank sector. Consider tightening your process on entries and exits going forward.

Defects: (1) reports a fabricated −100.4% loss computed from a placeholder `exit_actual_bdt: 0`, not a real exit; (2) reports a fabricated slippage grade for a trade with no actual exit fill; (3) narrates `UNDERPERFORMER` attribution as if it were a real, closed-trade finding; (4) offers process advice grounded entirely in numbers that don't describe anything that happened. Since plan 0020 Phase 1, **the script no longer emits any of those numbers** — `status` is `STILL_OPEN` and the four fabricated blocks are `null`. A narrative that produced the summary above would now have to invent every figure in it, which makes the failure far easier to catch downstream.

**After (institutional fund-risk synthesis — the only acceptable output for this bundle):**

> **DEBRIEF: OPEN · Trade still open. No debrief numbers available.**
>
> This position has not closed (`close_date` is empty; the invalidation trigger has not fired). The debrief returned `status: "STILL_OPEN"`: `pnl`, `execution_quality`, `attribution` and `outcome_classification` are all `null`, because there is no exit fill to measure.
>
> **What is known:** entry filled at 50.50 BDT against a 50.00 plan; the stop is 48.00, the target 60.00; qty 100.
>
> **Re-run this debrief once the position actually closes** (a real `close_date` and a positive `exit_actual_bdt`), and it will report execution quality, discipline rating against the stated trigger, and sector/index attribution at that time.
>
> **Scope:** this is a status check, not a completed debrief. Nothing here should inform sizing or process decisions on other trades.

---

## 8. Test Vectors (real fixtures, verified outputs)

```bash
python3 .agents/skills/dse-post-trade-debrief/scripts/debrief_analyzer.py --input .agents/skills/fixtures/skill6_disciplined_long.json
python3 -m pytest tests/skills/test_skills.py -q -k Skill6
```

| Fixture | Discipline | Slippage grade | Attribution | Outcome |
|---------|-----------|-----------------|--------------|---------|
| `skill6_disciplined_long.json` | `TIMELY` (lag 2, held 26 sessions) | `COSTLY` (194.86 bps) | `MIXED` | `WIN_MIXED` (net +6.23%) |
| `skill6_hopeless.json` | `HOPELESS` (held through trigger, lag 11) | `COSTLY` (3,730.39 bps) | `MIXED` | `LOSS_BY_DRAWDOWN` (net −11.5%) |
| `skill6_still_open.json` | `STILL_OPEN` (`status`), no close date | `null` | `null` | `null` |
| `skill6_closed_at_zero.json` | `DATA_QUALITY_FLAG` (`status`), close date set, `exit_actual_bdt: 0` | `null` | `null` | `null` |

Probe vectors (not fixtures, modifying `skill6_disciplined_long.json`): `direction: "SIDEWAYS"` gives `DIRECTION_INVALID`; `qty: null` or `qty: "100"` (string) both give `QTY_INVALID` or are coerced depending on which field — validate `qty` as a real positive integer before calling; `broker_commission_pct: 0.4` inflates commission to roughly 40% of notional with only a soft data-quality flag; a second `open_close_sector_bdt` key added ahead of the intended one changes `sector_label` and every downstream attribution number without an error.

---

## 9. Authority & Signature

- **Owner:** DSE Trading Assistant / Quant Desk
- **Engine version:** Tier-1 rules engine v2.1
- **Failure policy:** Default-closed on `direction`/`qty` validation and missing fields. Fails **open** on an unclosed trade (G1) — the AI layer's discipline-rating check is the only safeguard in the whole package for this failure mode, and it is mandatory, not optional.
