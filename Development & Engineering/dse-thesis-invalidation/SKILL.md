---
name: dse-thesis-invalidation
description: Atomic stress-test for a DSE BUY thesis. Deterministically computes reward-to-risk geometry, volume confirmation, trend integrity and overhead-resistance distance, emits mechanically stated invalidation triggers, and returns one of four dispositions (THESIS_INTACT, THESIS_INTACT_BUT_REVIEW_SIZING, THESIS_AT_RISK, BLOCKED_AT_GATE). The AI layer narrates it and may tighten it, never loosen it.
version: "1.1.0"
tags: ["dse", "trading", "thesis", "invalidation", "risk-reward", "volume", "trend"]
---

# DSE Thesis Invalidation (Skill 2 of 6)

> **Governing principle:** A thesis that cannot say what would prove it wrong is a hope. This skill states the exit conditions before entry, and tests whether the geometry, the volume and the trend justify the entry at all.

**Document status.** v1.1.0, 2026-09-28. Verified by executing `scripts/invalidation_checker.py` against the 4 Skill-2 fixtures and 20+ probe inputs (full suite 22/22).

**v1.0 discrepancies found and corrected here:** (a) the bad-geometry test vector expected `THESIS_AT_RISK`; the script returns `THESIS_INTACT_BUT_REVIEW_SIZING`. (b) v1.0 said a close above the 50-day high yields `overhead_resistance_distance_pct = null`; the script returns a negative number and adds `ABOVE_50D_HIGH`. (c) v1.0 said weekends and holidays produce an `OFF_HOURS_ACK` warning; this script has no `warnings` key at all. (d) The v1.0 example envelope showed `ADEQUATE` for `vol_ratio20 = 1.85` (actual: `STRONG_CONFIRMATION`) and omitted `verdict`, `metrics.rsi_14` and the fifth trigger.

---

## 0. Runtime invariants

1. **A crash is not a block unless the caller makes it one.** `null` in `close`, `stop_loss` or `target_price` raises an uncaught `TypeError` (exit code 1, empty stdout; verified). Treat any non-zero exit, empty or unparseable stdout as `BLOCKED_AT_GATE` and publish nothing.
2. **`null` is not "missing".** The required-field check tests key presence only. `ma_20: null` becomes `0.0`, which reads as `PARTIAL_ALIGNMENT` and can still return `THESIS_INTACT`. `vol_ratio20: null` becomes `0.0` and is mislabelled `LOW_VOLUME_PUMP_RISK`. The bundle builder must never emit `null` for a required numeric.
3. **Invalidation triggers are definitions, not evaluations.** The script has no price history, so it prints the conditions. Something else must watch them.
4. **Geometry, volume and trend only.** No compliance (Skill 1), no fundamentals (Skill 3), no sizing (Skill 4).
5. **Tighten, never loosen.** The AI layer may downgrade where §3.3 says so. It may not upgrade a disposition or recompute a metric.

---

## 1. Capabilities & Triggers

**Invoke** after Skill 1 returns `PASS`, whenever a BUY (or a re-entry) needs a thesis test; before sizing; whenever a user asks "what would make me wrong?".

**Trigger phrases:** "Stress-test this BUY", "Is the risk-reward worth it?", "Where is my invalidation?", "Is this breakout real or a pump?"

If any required field is absent the script returns `status: "ERROR"` and `disposition: "BLOCKED_AT_GATE"`. The AI layer must not supply stops, targets or moving averages from memory.

---

## 2. Input Contract

```json
{
  "ticker": "PUMPEDCO",
  "as_of_date": "2026-09-25",
  "verdict": "BUY",
  "strategy_ids": ["MOMENTUM_BREAKOUT"],
  "close": 105.0,
  "stop_loss": 95.0,
  "target_price": 125.0,
  "vol_ratio20": 0.65,
  "high_50": 110.0,
  "ma_20": 102.5,
  "ma_50": 99.0,
  "rsi_14": 58.0
}
```

| Field | Type | Required | Handling |
|-------|------|----------|----------|
| `ticker`, `verdict` | string | yes | `verdict` is upper-cased; the volume and RSI triggers are emitted only when it equals `BUY`. |
| `close`, `stop_loss`, `target_price` | number | yes | `float()`; `null` crashes (§0.1). Numeric strings are accepted. |
| `entry_mid` | number | optional | **The R/R anchor when present** (§3.1). The verdict's `_levels` publishes it; `close` is the fallback when it is absent, so pre-anchor payloads still run. `metrics.rr_anchor_source` says which was used. |
| `vol_ratio20` | number | yes (presence) | Today's volume over its 20-session average. `null`/`0` reads as thin volume. |
| `high_50`, `ma_20` | number | yes (presence) | `null` becomes `0.0`. `high_50 <= 0` disables overhead analysis; `ma_20 <= 0` drops the ma_20 trigger. |
| `ma_50` | number | optional | Absent or `null` gives `trend_status: "UNKNOWN"` and no flag. |
| `rsi_14` | number | optional | **Echoed only. It changes no flag and no disposition** (verified: `rsi_14: 95` still returns `THESIS_INTACT`). |
| `strategy_ids` | string[] | optional | Normalised (upper-case; spaces and hyphens to `_`) and mapped in §3.1. |
| `as_of_date` | string | accepted | **Not echoed, not validated.** No freshness or session-day check. |

---

## 3. Deterministic Pre-Execution

```bash
python3 .agents/skills/dse-thesis-invalidation/scripts/invalidation_checker.py --input thesis.json
cat thesis.json | python3 .agents/skills/dse-thesis-invalidation/scripts/invalidation_checker.py
```

Stdlib only: `argparse`, `json`, `math`, `sys`.

### 3.1 Rules exactly as implemented

**Reward-to-risk.** Measured from the **anchor**: `rr_anchor = entry_mid` when the payload carries it, else `close`. `downside = rr_anchor − stop_loss`; `upside = target_price − rr_anchor`; `R/R = upside / downside`, rounded to 2 dp in `metrics`, banded on the unrounded value. The stop and target are the verdict's `_levels` outputs, which are derived from `entry_mid` (the asymmetric band's midpoint) — so with the anchor present this skill reproduces the verdict's own `risk_reward` instead of re-anchoring the same levels to the close, which read differently on every band-clamped name (plan 0018 §20: median gap 0.303, worst 92.414). `metrics.rr_anchor` and `metrics.rr_anchor_source` (`"entry_mid"` / `"close"`) name what was used.

| `press_tests.reward_to_risk` | Condition |
|------------------------------|-----------|
| `ASYMMETRIC_FAVORABLE` | `R/R >= 2.5` |
| `ACCEPTABLE` | `1.8 <= R/R < 2.5` |
| `UNFAVORABLE_GEOMETRY` | `R/R < 1.8`, including negative (target at or below close) |
| `DEGENERATE` | `downside <= 0` (stop at or above the anchor); `metrics.reward_to_risk` is the string `"infinite"` |

**Volume:** `STRONG_CONFIRMATION` at `vol_ratio20 >= 1.8`; `ADEQUATE` at `>= 1.2`; else `LOW_VOLUME_PUMP_RISK`.

**Trend integrity:** `INTACT_UPTREND` (`close > ma_20 > ma_50`); `PARTIAL_ALIGNMENT` (`close > ma_20`); `WEAKENING` (`close > ma_50` only); `STRUCTURAL_BREAKDOWN` (`close` at or below both); `UNKNOWN` (`ma_50` absent).

**Overhead:** `overhead_resistance_distance_pct = (high_50 − close) / close × 100` when `high_50 > 0` and `close > 0`, else `null`. It is negative when `close` is above the 50-day high.

**Failure flags** (verbatim strings):

| Flag | Fires when |
|------|-----------|
| `UNFAVORABLE_GEOMETRY (R/R < 1.8 or degenerate stop)` | band is `UNFAVORABLE_GEOMETRY` or `DEGENERATE` |
| `LOW_VOLUME_PUMP_RISK (vol_ratio20<1.2 during breakout)` | volume band is `LOW_VOLUME_PUMP_RISK`, **for any driver**, not only breakouts |
| `STRUCTURAL_BREAKDOWN (close < ma_50)` | trend is `STRUCTURAL_BREAKDOWN` (in fact: close at or below both averages) |
| `ABOVE_50D_HIGH (no historic ceiling; trend extension risk)` | `overhead_pct < 0` |

**Disposition:** no flags → `THESIS_INTACT`; exactly one flag and it is `UNFAVORABLE_GEOMETRY` → `THESIS_INTACT_BUT_REVIEW_SIZING`; anything else → `THESIS_AT_RISK`.

**Invalidation triggers** (each a fixed string; the count varies):

1. `Daily close < <stop_loss> BDT (stop_loss).` always.
2. `Two consecutive daily closes below ma_20 (<ma_20> BDT).` when `ma_20 > 0`.
3. `Volume dries up: vol_ratio20 < 0.7 for 3+ sessions.` when `verdict == BUY`.
4. `RSI-14 weekly lower-high breakdown (single-print < 40).` when `verdict == BUY`.
5. `Failure to take out 50-day high (<high_50> BDT) on a closing basis within 5 sessions.` when `0 < overhead_pct <= 5.0`.

**Thesis driver** (`thesis_driver`): first match in priority order `volume_breakout` > `momentum_breakout` > `trend_following` > `mean_reversion` > `value_rerating`. Mappings: `VOLUME_BREAKOUT`; `MOMENTUM_BREAKOUT`, `MOMENTUM`, `BREAKOUT`; `EMA_ALIGNMENT`, `TREND_FOLLOWING`, `SUPERTREND`; `MEAN_REVERSION`; `VALUE`, `VALUE_RERATING`. Empty or unmapped ids give `"unspecified"` silently.

### 3.2 Envelope

Real output for `fixtures/skill2_low_volume_pump.json`:

```json
{
  "status": "OK",
  "thesis_driver": "momentum_breakout",
  "strategy_ids": ["MOMENTUM_BREAKOUT"],
  "ticker": "PUMPEDCO",
  "verdict": "BUY",
  "metrics": {
    "close": 105.0, "stop_loss": 95.0, "target_price": 125.0,
    "upside_at_target_bdt": 20.0, "downside_to_stop_bdt": 10.0,
    "reward_to_risk": 2.0, "vol_ratio20": 0.65, "high_50": 110.0,
    "overhead_resistance_distance_pct": 4.76, "ma_20": 102.5, "ma_50": 99.0,
    "rsi_14": 58.0, "trend_status": "INTACT_UPTREND"
  },
  "press_tests": {
    "volume_confirmation": "LOW_VOLUME_PUMP_RISK",
    "reward_to_risk": "ACCEPTABLE",
    "trend_integrity": "INTACT_UPTREND"
  },
  "failure_flags": ["LOW_VOLUME_PUMP_RISK (vol_ratio20<1.2 during breakout)"],
  "invalidation_triggers": [
    "Daily close < 95.00 BDT (stop_loss).",
    "Two consecutive daily closes below ma_20 (102.50 BDT).",
    "Volume dries up: vol_ratio20 < 0.7 for 3+ sessions.",
    "RSI-14 weekly lower-high breakdown (single-print < 40).",
    "Failure to take out 50-day high (110.00 BDT) on a closing basis within 5 sessions."
  ],
  "disposition": "THESIS_AT_RISK"
}
```

| Key | Type | Notes |
|-----|------|-------|
| `status` | string | `OK`, `ERROR` |
| `disposition` | string | `THESIS_INTACT`, `THESIS_INTACT_BUT_REVIEW_SIZING`, `THESIS_AT_RISK`, `BLOCKED_AT_GATE` |
| `metrics.reward_to_risk` | number **or** `"infinite"` | Type union; check before doing anything numeric with it. |
| `metrics.rr_anchor`, `metrics.rr_anchor_source` | number / string | The anchor R/R was measured from, and which field supplied it (`"entry_mid"` or `"close"`). Quote the anchor when narrating geometry. |
| `metrics.overhead_resistance_distance_pct`, `metrics.ma_50` | number or null | |
| `press_tests.*` | string | Enumerations in §3.1. |

Error envelope (missing fields or unparseable input): `{"status": "ERROR", "reasons": ["MISSING_FIELDS:a,b"] or ["PARSE_ERROR: ..."], "failure_flags": ["MISSING_FIELDS"] or ["PARSE_ERROR"], "disposition": "BLOCKED_AT_GATE"}`.

### 3.3 Gap register (verified 2026-09-28; the script is not modified)

| ID | Verified behaviour | Failure mode | Compensating control |
|----|--------------------|--------------|----------------------|
| G1 | `null` in `close`/`stop_loss`/`target_price` crashes with no stdout. `null` `ma_20`, `vol_ratio20`, `high_50` are coerced to `0.0`. | Missing data reads as a weak-trend or thin-volume finding, or as a clean `THESIS_INTACT`. | Non-zero exit or empty stdout ⇒ `BLOCKED_AT_GATE`. AI layer checks the bundle for `null` in required numerics before trusting any disposition. |
| G2 | `stop_loss >= rr_anchor` returns `R/R = "infinite"`, band `DEGENERATE`, disposition **`THESIS_INTACT_BUT_REVIEW_SIZING`**. `target_price <= rr_anchor` returns a negative R/R (e.g. −0.36) with the same disposition. | "Keep the BUY, review sizing" is the wrong instruction for a stop that sits above entry or a target below it. | **Hard floor:** `press_tests.reward_to_risk == "DEGENERATE"` or `metrics.upside_at_target_bdt <= 0` ⇒ do not publish BUY; report invalid geometry and request corrected levels. |
| G3 | A close above `high_50` adds `ABOVE_50D_HIGH` and, if it is the only flag, returns `THESIS_AT_RISK` (verified: close 224, `high_50` 222, R/R 2.40). A textbook breakout therefore scores as at-risk. | Over-conservative on precisely the setup a momentum thesis wants. | Keep the disposition (never loosen). Narrate it honestly: state that `ABOVE_50D_HIGH` is the sole flag and quote the clean volume and R/R fields. Recommended patch: exempt breakout drivers or rename the flag. |
| G4 | Triggers are static text. The RSI trigger references a weekly RSI the bundle does not carry. | Nothing watches them. | Monitoring layer owns evaluation; Skill 5 covers held positions. State "not being monitored" if no monitor exists. |
| G5 | Empty or unmapped `strategy_ids` ⇒ `thesis_driver: "unspecified"`, no flag, no warning. | Invalidation logic is not tied to a strategy. | AI layer discloses "thesis driver unspecified". |
| G6 | `rsi_14` affects nothing. `as_of_date` is neither echoed nor checked; fixtures dated 2026-09-25 fall on a Friday, a DSE closed day. | Overbought or stale setups pass. | AI layer quotes RSI and the bundle date and weekday as unmodelled context. It may not use RSI to override the script. |
| G7 | Flag text drifts: `LOW_VOLUME_PUMP_RISK` fires for any driver; `STRUCTURAL_BREAKDOWN` means at or below **both** averages. | Misquotes the rule. | Quote flag **codes**; describe the rule from §3.1. |

---

## 4. Reasoning Rubric (AI layer, post-script)

1. **Validate transport.** Exit 0, JSON parses, `status == "OK"`. Otherwise blocked; report `reasons`.
2. **Apply the G1 and G2 guards** before reading the disposition.
3. **Map the disposition.**
   - `THESIS_INTACT`: the thesis may proceed to Skills 3 and 4 (still subject to Skill 1).
   - `THESIS_INTACT_BUT_REVIEW_SIZING`: proceed only with finite, positive geometry; cite `reward_to_risk` and hand the size decision to Skill 4. Never say "the thesis is fine" without the sub-1.8 R/R next to it.
   - `THESIS_AT_RISK`: do not publish BUY. Downgrade to OBSERVE/WAIT and name every entry in `failure_flags`. If `UNFAVORABLE_GEOMETRY` and `LOW_VOLUME_PUMP_RISK` co-occur, say plainly that the setup fails on both price and participation.
4. **Quote `invalidation_triggers` verbatim,** then state that they are conditions to monitor, and say who monitors them.
5. **Disclose `thesis_driver`** and, if `unspecified`, that no strategy was tied to the trade.
6. **Never recompute** R/R, percentages or distances. Cite `metrics` and `press_tests`.
7. **State scope** (what was and was not tested).

---

## 5. High-Trust Output Protocol

- **Known facts:** every `metrics` and `press_tests` value; the flags; the triggers.
- **Working assumptions (label them):** `stop_loss` and `target_price` are levels supplied by the strategy or the user, not a forecast; `close` is the latest session close; `ma_*`, `high_50` and `vol_ratio20` are Tier-1 computations from DSE daily bars.
- **Invalidates the result:** a new close, a changed stop or target, a gap through the stop, a corporate action, a change of settlement window (category change).
- **Missing information (state it):** event calendar (results, record dates, AGM), fundamentals, market breadth, and, because the bundle carries no `category`, the settlement window unless Skill 1 supplied it.

---

## 6. DSE Market Microstructure Notes for Thesis Testing

Dated 2026-09-28; verify against current DSE notices before quoting.

- **The stop is a plan, not a fill.** The stop trigger is a *daily close* below the level; the exit itself needs a settled holding and a bid. A/B/N shares settle T+2 and Z shares T+3, counted in trading days (Sunday to Thursday). A Thursday fill is unsellable until Monday (A/B/N) or Tuesday (Z), so the first sessions carry no working stop. Holidays extend this. `downside_to_stop_bdt` is therefore a best case.
- **Price-limit lock-outs break R/R.** DSE circuit bands are set by the exchange or regulator and have been changed by directive (for example a temporary 2.0% downward-only limit in March 2022). A stock that locks at its lower band offers no bids, so the realised loss can exceed the stop distance and the exit can be deferred by sessions. Read live band values from Tier-1; never assume a percentage.
- **Volume near a band is ambiguous.** In price-limited markets, trading typically thins out while a stock is locked at a band. A low `vol_ratio20` on a stock closing at or near `circuit_up` may reflect a lock rather than disinterest. Treat the flag as unresolved and let Skill 1's chase trap decide entry. Where the stock is far from the band, low volume on a breakout is the classic thin-float pump signature.
- **Weekend gap.** DSE is closed Friday and Saturday. News published then cannot be traded until Sunday, and the gap can jump the stop.
- **Reporting basis.** DSE issuers publish unaudited quarterly and audited annual results. Price reactions to results or dividend dates can override any technical structure, and this bundle has no event calendar.
- **No shorting.** `AGENTS.md` records short selling as illegal on DSE, so "invalidated" means exit or stay out, never reverse.

---

## 7. Institutional Narrative Exemplar

Real fixture: `skill2_low_volume_pump.json`. Every number is from the bundle or envelope.

**Before (naive LLM summary; do not emit):**

> PUMPEDCO is a healthy breakout: price sits above its 20 and 50-day averages, reward-to-risk is a solid 2.0, and RSI at 58 leaves room to run. Volume is a bit light but breakouts often start quietly. BUY with a 95 stop and a 125 target, roughly 19% upside.

Defects: (1) buries a `THESIS_AT_RISK` disposition; (2) explains away `LOW_VOLUME_PUMP_RISK`; (3) "roughly 19%" is a number the envelope does not contain (it emits `upside_at_target_bdt: 20.0`); (4) treats 95 as a guaranteed exit; (5) uses RSI, which the script ignores, as if it supported the thesis; (6) says nothing of what would prove the trade wrong.

**After (institutional fund-risk synthesis):**

> **THESIS TEST: PUMPEDCO · BUY · disposition THESIS_AT_RISK. No BUY published.**
>
> **Why:** the geometry passes (reward 20.00 BDT against 10.00 BDT of risk, R/R 2.0, `ACCEPTABLE`) and the trend is `INTACT_UPTREND` (close 105.00 above ma_20 102.50 above ma_50 99.00). The failure is participation: `vol_ratio20` is 0.65 against the 1.2 floor, flagged `LOW_VOLUME_PUMP_RISK`. A breakout on thin volume is the pattern most exposed to a reversal once the few buyers stop.
>
> **What to watch (conditions the script prints; it does not monitor them):** daily close below 95.00; two closes below 102.50; `vol_ratio20` under 0.7 for three sessions or more; a weekly RSI lower-high break under 40; failure to close above the 110.00 50-day high (4.76% overhead) within 5 sessions.
>
> **Boundaries:** 95.00 is a closing-basis level. A gap or a lower-band lock can put the exit below it, and shares bought now cannot be sold until they settle (T+2 for A/B/N, T+3 for Z; the bundle carries no category, so the window is unconfirmed).
>
> **What would change this:** a fresh bundle with `vol_ratio20` at or above 1.2 (`ADEQUATE`). It would still need Skills 1, 3 and 4.
>
> **Not verified:** why volume is light (free float, event timing, a shortened session); the event calendar; fundamentals. Bundle date 2026-09-25 is a Friday, a DSE closed day, so confirm the data is from the last trading session.
>
> **Scope:** geometry, volume and trend only. No compliance, fundamental or sizing check ran.

---

## 8. Test Vectors (real fixtures, verified outputs)

```bash
python3 .agents/skills/dse-thesis-invalidation/scripts/invalidation_checker.py --input .agents/skills/fixtures/skill2_intact.json
python3 -m pytest tests/skills/test_skills.py -q -k Skill2
```

| Fixture | Ticker | R/R | Volume / R/R / trend | Flags | Driver | Disposition |
|---------|--------|-----|----------------------|-------|--------|-------------|
| `skill2_intact.json` | SQURPHARMA | 2.09 | `STRONG_CONFIRMATION` / `ACCEPTABLE` / `INTACT_UPTREND` | none | `momentum_breakout` | `THESIS_INTACT` |
| `skill2_low_volume_pump.json` | PUMPEDCO | 2.0 | `LOW_VOLUME_PUMP_RISK` / `ACCEPTABLE` / `INTACT_UPTREND` | `LOW_VOLUME_PUMP_RISK` | `momentum_breakout` | `THESIS_AT_RISK` |
| `skill2_bad_geom.json` | MEANREVERT | 0.7 | `ADEQUATE` / `UNFAVORABLE_GEOMETRY` / `INTACT_UPTREND` | `UNFAVORABLE_GEOMETRY` | `mean_reversion` | `THESIS_INTACT_BUT_REVIEW_SIZING` |
| `skill2_structural_breakdown.json` | BROKEN | 2.0 | `LOW_VOLUME_PUMP_RISK` / `ACCEPTABLE` / `STRUCTURAL_BREAKDOWN` | `LOW_VOLUME_PUMP_RISK`, `STRUCTURAL_BREAKDOWN` | `trend_following` | `THESIS_AT_RISK` |

Probe vectors (modify `skill2_intact.json`): `stop_loss 220` gives `"infinite"`, `DEGENERATE`, `THESIS_INTACT_BUT_REVIEW_SIZING`; `target_price 215` gives R/R −0.36; `close 224, high_50 222, target_price 260` gives `THESIS_AT_RISK` with `ABOVE_50D_HIGH` alone (R/R 2.40, overhead −0.89); `ma_20: null` gives `PARTIAL_ALIGNMENT` and `THESIS_INTACT`; `vol_ratio20: null` gives `LOW_VOLUME_PUMP_RISK`; `close: null` crashes (exit 1); `vol_ratio20` 1.2 gives `ADEQUATE`, 1.8 gives `STRONG_CONFIRMATION`; `target_price 250` gives R/R 3.36, `ASYMMETRIC_FAVORABLE`.

---

## 9. Authority & Signature

- **Owner:** DSE Trading Assistant / Quant Desk
- **Engine version:** Tier-1 rules engine v2.1
- **Failure policy:** Default-closed at the orchestrator. The script fails closed on missing keys and malformed JSON, and fails open on the gaps in §3.3.
