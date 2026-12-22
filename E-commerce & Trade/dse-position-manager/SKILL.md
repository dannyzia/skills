---
name: dse-position-manager
description: Stateless, deterministic state machine for an open DSE holding. On every call it evaluates the position fresh against six precedence-ordered states (FULL_EXIT, TRIM_EXHAUSTION, TIGHTEN_STOP_BREAK_EVEN, HOLD_TREND_INTACT, MONITOR, NO_POSITION), respects T+2/T+3 settlement by downgrading any exit or trim to HOLD_UNSETTLED, and never remembers a prior tightened stop between calls.
version: "1.1.0"
tags: ["dse", "trading", "position-management", "state-machine", "settlement", "stop-management"]
---

# DSE Position Manager (Skill 5 of 6)

> **Governing principle:** A held position gets re-judged from scratch on every tick, against the same six states in the same order, every time. Nothing here remembers yesterday's decision.

**Document status.** v1.1.1, 2026-09-29. Verified by executing `scripts/position_state_machine.py` against the 5 Skill-5 fixtures and 15+ probe inputs. v1.1.1 reflects plan 0020 Phase 3 (`is_settled` parsed strictly, G2) and Phase 4 (a missing `ma_50` preserved as `null`, G3). G3 is a deliberate, **more protective** behaviour change: a bundle omitting `ma_50` that is otherwise structurally weak now returns `FULL_EXIT` where it previously returned `MONITOR`.

**v1.0 discrepancy corrected here:** the field `tightened_already` is emitted in every non-`NO_POSITION` result but is **hardcoded `false`**; the script has no memory of a prior call, so nothing ever sets it `true`. Do not use it to imply history is tracked.

---

## 0. Runtime invariants

1. **Stateless means genuinely stateless.** Every call recomputes from the bundle alone. If a stop was tightened to breakeven last session, this script does not know that unless the caller passes the *new* `stop_loss` in this bundle. The orchestrator, not the script, is the state store.
2. **Coercion, not crash, for the numeric core — except `avg_cost`, and except `ma_50`'s absence.** `close`, `rsi_14`, `stop_loss`, `ma_20`, `macd_hist`, `vol_ratio20`, `target_price`, `circuit_up`, `circuit_down` all pass through `_f()`: missing or `null` becomes `0.0` silently. `avg_cost <= 0` is the one value explicitly checked and returns a hard `ERROR`. A **missing `ma_50` is deliberately preserved as `None`**, not coerced — coercing it to `0.0` made the structural-breakdown clause of `FULL_EXIT` unreachable (§3.3, G3).
3. **`is_settled` is parsed strictly, and fails closed.** It must be a JSON boolean; a string is accepted only if it spells one (`true`/`1`/`yes`, or `false`/`0`/`no`/empty), and anything else is treated as **unsettled** rather than by Python truthiness. `bool("false")` is `True`, and a settlement gate that can be opened by a stringified `false` is no gate at all (§3.3, G2).
4. **`circuit_down` is accepted and echoed in `metrics`. It drives no state.** There is no seller-lockout detection in this script (§3.3, G4).
5. **Tighten, never loosen.** The AI layer may escalate caution. It may not recommend a larger trim/exit than the script did, or override `HOLD_UNSETTLED`.

---

## 1. Capabilities & Triggers

**Invoke** on every scheduled tick for every held position (`holding_quantity > 0`), and on demand whenever a user asks "what should I do with my BEXIMCO position?", "should I take profit?", "is my stop still right?"

**Trigger phrases:** "Check my open positions", "Should I trim SQURPHARMA here?", "Move my stop to breakeven if I'm up."

Missing a required field returns `{"status": "ERROR", "reasons": ["MISSING_FIELDS:<list>"]}`. `avg_cost <= 0` on a non-flat position returns `{"status": "ERROR", "reasons": ["AVG_COST_INVALID (must be > 0)"]}` (verified).

---

## 2. Input Contract

```json
{
  "ticker": "SQURPHARMA",
  "as_of_date": "2026-09-25",
  "holding_quantity": 100,
  "avg_cost": 200.00,
  "is_settled": true,
  "close": 218.40,
  "ma_20": 212.10,
  "ma_50": 208.50,
  "rsi_14": 61.4,
  "macd_hist": 1.20,
  "vol_ratio20": 1.85,
  "stop_loss": 209.00,
  "target_price": 238.00,
  "circuit_up": 240.20,
  "circuit_down": 196.60
}
```

| Field | Type | Required | Handling |
|-------|------|----------|----------|
| `ticker` | string | yes | Echoed. |
| `holding_quantity` | integer | yes | `<= 0` short-circuits to `NO_POSITION` before any other check, including `avg_cost` validation. |
| `avg_cost` | number | yes | Must be `> 0` on a non-flat position, or the run errors. |
| `is_settled` | **JSON boolean** | yes (presence) | `_strict_bool()`. A string is read only if it spells a boolean; anything unrecognised falls closed to **unsettled** (G2). |
| `close`, `rsi_14`, `stop_loss`, `ma_20` | number | yes (presence) | Coerced via `_f()`; `null` becomes `0.0`, not an error. |
| `ma_50` | number | optional | **Preserved as `null` when absent or `null`** — not coerced to `0.0` (G3). A present, parseable number is used as-is. |
| `macd_hist`, `vol_ratio20`, `target_price`, `circuit_up`, `circuit_down` | number | optional | Absent or `null` all become `0.0`. |
| `as_of_date` | string | optional | Echoed, never validated. |

---

## 3. Deterministic Pre-Execution

```bash
python3 .agents/skills/dse-position-manager/scripts/position_state_machine.py --input position.json
cat position.json | python3 .agents/skills/dse-position-manager/scripts/position_state_machine.py
```

Stdlib only: `argparse`, `json`, `sys`.

### 3.1 The six states, in the exact precedence order tested

Evaluated top to bottom; the **first** match wins.

| Order | State | Fires when | `transaction_recommended` |
|-------|-------|-----------|---------------------------|
| 0 | `NO_POSITION` | `holding_quantity <= 0` | `HOLD` |
| 1 | `FULL_EXIT` | `close < stop_loss` **or** structural breakdown (`close < ma_20` **and** (`ma_50` absent **or** `close < ma_50`) **and** `rsi_14 < 35`) | `EXIT` (100% of qty) if settled; `HOLD_UNSETTLED` if not |
| 2a | `TRIM_EXHAUSTION` | `target_price > 0` and `close >= target_price` | `TRIM` (30% of qty) if settled; `HOLD_UNSETTLED` if not |
| 2b | `TRIM_EXHAUSTION` | `rsi_14 > 75.0` **and** `vol_ratio20 < 0.8` (strict; `rsi_14 == 75.0` does not fire) | same as above |
| 2c | `TRIM_EXHAUSTION` | `circuit_up > 0` and `close >= circuit_up × 0.985` | same as above |
| 3 | `TIGHTEN_STOP_BREAK_EVEN` | unrealized P&L `>= 5.0%` **and** current `stop_loss` is below `avg_cost × 1.008` (the 0.8% breakeven floor) | `ADJUST_STOP` to `avg_cost × 1.008`, rounded to 2 dp |
| 4 | `HOLD_TREND_INTACT` | `close > ma_20` **and** `50 <= rsi_14 <= 70` **and** `macd_hist >= 0` | `HOLD` |
| 5 | `MONITOR` (fallback) | none of the above | `HOLD` |

**Precedence in practice:** if `close` is simultaneously above `target_price` and within 1.5% of `circuit_up`, `TARGET_HIT` (2a) wins over `UPPER_CIRCUIT_TOUCH` (2c) — verified. `FULL_EXIT`'s structural-breakdown test needs `ma_50` to be an actual positive number: because `_f()` coerces a missing `ma_50` to `0.0` rather than leaving it `None`, and `close < 0.0` is essentially never true, an absent `ma_50` **disables the structural-breakdown path entirely** (the stop-loss breach path in `FULL_EXIT` still works independently). RSI between 70 and 75 inclusive, and RSI above 75 with `vol_ratio20 >= 0.8`, both fall through to `MONITOR`, not `TRIM_EXHAUSTION`.

**Settlement gate.** When `FULL_EXIT` or `TRIM_EXHAUSTION` fires on an unsettled holding, `state` still records the underlying finding (e.g. `"FULL_EXIT"`), but `status` becomes `"HOLD_UNSETTLED"`, `transaction_recommended` becomes `"HOLD_UNSETTLED"`, the trim/exit percentage is zeroed, and a `warnings` entry is added (e.g. `FULL_EXIT_BLOCKED_BY_SETTLEMENT`). The underlying reason is not lost, but no sell action is authorised.

**Breakeven eligibility.** Reported in every result via `breakeven.eligible` / `breakeven.reason`, independent of which state fired: `false` with `"P&L=<x>% < +5.0% trigger"` when P&L is under 5%; `false` with `"STOP_LOSS_ALREADY_HIGHER_THAN_BREAKEVEN_FLOOR (...)"` when the current stop is already at or above the 0.8% floor; `true` only inside state 3.

### 3.2 Envelope

Real output for `fixtures/skill5_full_exit_unsettled.json` (BEXIMCO, stop broken, holding unsettled):

```json
{
  "status": "HOLD_UNSETTLED",
  "ticker": "BEXIMCO", "state": "FULL_EXIT", "action_required": true,
  "transaction_recommended": "HOLD_UNSETTLED", "rationale_code": "STOP_BROKEN_AND_SETTLED",
  "is_settled": false,
  "metrics": {"close": 105.0, "avg_cost": 150.0, "holding_quantity": 1000, "unrealized_pnl_pct": -30.0, "unrealized_pnl_bdt": -45000.0, "distance_to_stop_pct": -3.81, "distance_to_target_pct": 61.9, "breakeven_floor_bdt": 151.2},
  "breakeven": {"eligible": false, "reason": "P&L=-30.00% < +5.0% trigger"},
  "tightened_already": false,
  "recommendation": {"action": "HOLD_UNSETTLED", "new_stop_loss_bdt": 109.0, "trim_qty_pct": 0.0, "exit_qty_pct": 0.0, "next_review": "next_session_open"},
  "warnings": ["FULL_EXIT_BLOCKED_BY_SETTLEMENT: holding_quantity=1000 but is_settled=False. T+2/T+3 not cleared."]
}
```

Note `rationale_code: "STOP_BROKEN_AND_SETTLED"` even though the position is in fact **unsettled** — the code names the trigger condition (stop broken), not the settlement outcome; read `status` and `warnings` for the settlement state, not the rationale code's literal wording.

| Key | Type | Values |
|-----|------|--------|
| `status` | string | `OK`, `NO_POSITION`, `HOLD_UNSETTLED`, `ERROR` |
| `state` | string | the six in §3.1 |
| `transaction_recommended` | string | `HOLD`, `EXIT`, `TRIM`, `ADJUST_STOP`, `HOLD_UNSETTLED` |
| `rationale_code` | string | `NO_OPEN_POSITION`, `STOP_BROKEN_AND_SETTLED`, `STRUCTURAL_BREAKDOWN`, `TARGET_HIT`, `RSI_OVERBOUGHT_VOLUME_SHRINK`, `UPPER_CIRCUIT_TOUCH`, `PNL_OVER_5PCT_AND_STOP_BELOW_FLOOR`, `TREND_OK`, `WITHIN_TOLERANCE` |

### 3.3 Gap register (verified 2026-09-28)

A row marked **Closed by plan 0020** was a live defect in the script itself, fixed at the source; its compensating control is retained as redundant defence-in-depth rather than as the only defence. The remaining rows are script behaviours that are still open.

| ID | Verified behaviour | Failure mode | Compensating control |
|----|--------------------|--------------|----------------------|
| G1 | `close: null` is coerced to `0.0`, which is almost always below `stop_loss`, so a missing price returns `FULL_EXIT` / `EXIT` — a plausible-looking sell recommendation produced by missing data, not a real signal (verified). | A data outage can trigger a live exit instruction. | Before trusting `FULL_EXIT`, confirm `close` was actually present and non-zero in the bundle. A `close` of exactly `0` (or absurdly low relative to `avg_cost`) is a data-quality failure, not a market event. |
| G2 | **Closed by plan 0020 (Phase 3, 2026-09-29).** *Previously:* `is_settled: "false"` (string) is truthy, so an unsettled holding with a broken stop returned a plain `EXIT`, not `HOLD_UNSETTLED` (same defect class as Skill 1 G2). *Now:* `is_settled` goes through a strict boolean parser — a real JSON boolean, or a string that spells one (`true`/`1`/`yes` → settled; `false`/`0`/`no`/empty → unsettled), and **unsettled** for anything it cannot confidently read as true. Fail-closed, because this flag gates a sell. | *(historical)* A real sell instruction issued for shares that cannot legally be sold yet. | **Now redundant defence-in-depth:** the state machine downgrades any exit or trim to `HOLD_UNSETTLED` regardless of how `is_settled` was typed. A bundle builder that stringifies booleans is still a pipeline defect worth surfacing, but it can no longer authorise a sell. |
| G3 | **Closed by plan 0020 (Phase 4, 2026-09-29).** *Previously:* an absent `ma_50` was coerced to `0.0`, so `ma_50 is None` could never be true and `close < 0.0` never held — the structural-breakdown clause of `FULL_EXIT` was unreachable in practice, and a position breaking down under both averages with weak RSI returned `MONITOR` if `ma_50` had simply never been supplied. *Now:* a missing (or unparseable) `ma_50` stays `None`, so the clause fires as evidently intended and `metrics.ma_50` reports an honest JSON `null` rather than a fabricated `0.0`. | *(historical)* A structurally broken position got no `FULL_EXIT` signal because a field was missing. | **Now redundant defence-in-depth:** `FULL_EXIT` / `STRUCTURAL_BREAKDOWN` now fires on `close < ma_20` + `rsi_14 < 35` regardless of whether `ma_50` was supplied. **Behaviour change (more protective, by design):** a bundle that omits `ma_50` and is otherwise weak now returns `FULL_EXIT` where it previously returned `MONITOR`. A consumer comparing `metrics.ma_50 == 0` to detect "not supplied" must now compare against `null` — the fabricated zero is gone. |
| G4 | `circuit_down` is accepted and appears in `metrics`, but no state, rationale or recommendation ever reads it. A position sitting at its lower band — unsellable regardless of the stop — gets the same `FULL_EXIT`/`EXIT` recommendation as a position with an open, liquid book. | The skill cannot distinguish "sell it" from "you cannot sell it right now." | AI layer separately checks `close` against `circuit_down` (a lock is `close <= circuit_down`, approximately) before presenting `EXIT`/`TRIM` as immediately executable; if locked, say so explicitly and expect the state to persist next tick. |
| G5 | `tightened_already` is hardcoded `false` in every response; nothing in the script sets it otherwise. | Reads as if history were tracked. | Never cite `tightened_already` as evidence a stop has or has not been moved before. The orchestrator's own record of the last `new_stop_loss_bdt` it sent back as this bundle's `stop_loss` is the only real history. |
| G6 | `rationale_code` names the *triggering condition*, not the settlement outcome — `STOP_BROKEN_AND_SETTLED` fires whether or not the position is actually settled (verified on an unsettled fixture). | Misleading if quoted in isolation. | Always pair `rationale_code` with `status` and, when present, `warnings`. |
| G7 | Missing `macd_hist` defaults to `0.0`, which satisfies `macd_hist >= 0` in `HOLD_TREND_INTACT` — a genuinely absent MACD reads identically to a MACD histogram that is exactly and meaningfully zero. | A trend-intact call can rest partly on data that was never supplied. | Disclose when `macd_hist` was absent from the bundle rather than a true `0.0`. |

---

## 4. Reasoning Rubric (AI layer, post-script)

1. **Validate transport** (exit 0, JSON parses, `status` present). `status: "ERROR"` (bad `avg_cost` or missing fields) means no recommendation was computed — surface the reason and stop.
2. **`NO_POSITION`:** nothing to manage; do not fabricate a monitoring note.
3. **`HOLD_UNSETTLED`:** state the underlying `state`/`rationale_code` as the *finding*, and separately state that no transaction can execute until settlement, citing the T+2/T+3 rule for the position's category (obtain the category from elsewhere in the pipeline; this bundle does not carry it).
4. **`FULL_EXIT`, settled:** publish the exit at the size given (`exit_qty_pct: 100.0`). Run G1 and G4 first — confirm `close` was real data and check `circuit_down` yourself before calling it immediately executable.
5. **`TRIM_EXHAUSTION`, settled:** publish the trim (`trim_qty_pct: 30.0`) with the specific rationale (target hit, overbought-and-thinning, or ceiling touch — never blur these).
6. **`TIGHTEN_STOP_BREAK_EVEN`:** report the new stop exactly as computed; state it protects the breakeven floor (cost plus a small buffer), not that it locks in the full unrealized gain.
7. **`HOLD_TREND_INTACT` / `MONITOR`:** no action. State `breakeven.reason` if the user has asked about locking in gains, since it explains why nothing changed even at a solid unrealized profit.
8. **Never claim `tightened_already` reflects history** (G5). `ma_50` is no longer coerced to a fabricated `0.0` (G3), so `metrics.ma_50` is `null` when the bundle omitted it — if the structural-breakdown clause fired on an absent `ma_50`, say so in the narrative rather than presenting it as a confirmed long-term-average break.
9. **State scope:** this position only, this tick only. No portfolio-level view (Skill 4), no fresh thesis re-test (Skill 2).

---

## 5. High-Trust Output Protocol

- **Known facts:** every `metrics` value and the state/recommendation fields.
- **Working assumptions (label them):** `close` is the latest session's close, not an intraday tick; `stop_loss` and `target_price` reflect the levels currently on file for this position, which may or may not be the levels the trader most recently set manually.
- **Invalidates the result:** any fill, any manually adjusted stop or target since the bundle was built, a new session's close, a settlement date crossing.
- **Missing information (state it):** the position's DSE category (needed to state the exact settlement date), whether a working stop order actually sits at the exchange or exists only in this system, and — per G4 — the live circuit-down proximity, which this skill does not check.

---

## 6. DSE Market Microstructure Notes for Held Positions

Dated 2026-09-28; verify against current notices before quoting.

- **`HOLD_UNSETTLED` is the settlement wall made concrete.** Categories A, B and N settle T+2, Z settles T+3, counted in trading days over a Sunday–Thursday week (Skill 1 §6.2). A position bought Wednesday cannot be exited — regardless of what this state machine recommends — until Sunday (A/B/N) or Monday (Z); a Thursday buy carries the entire Friday–Saturday closure as additional unsellable time.
- **A `FULL_EXIT` recommendation is not a guaranteed fill.** If the stock is locked at its lower circuit band, there may be no bids inside the band at all; the position stays open regardless of the recommendation, and (per G4) this skill will not tell you that is happening. Read `close` against the day's live `circuit_down` (from Tier-1, not from this envelope's static field) before assuming an exit is immediately executable.
- **`TRIM_EXHAUSTION` at the upper circuit is a race, not a target.** `circuit_up × 0.985` is the same 1.5%-of-band threshold Skill 1 uses on entry; on exit, being this close to the ceiling can mean a thin, bid-only order book on the other side too — a trim recommended here may also not fill at the marked price.
- **No naked shorting.** Every exit and trim this skill can recommend reduces an existing long; there is no short-side management path, per the DSE-wide prohibition recorded in `AGENTS.md`.
- **Breakeven stops are a discipline tool, not a DSE rule.** The 0.8% floor (roughly covering round-trip brokerage) is this project's convention, not a regulatory requirement.

---

## 7. Institutional Narrative Exemplar

Real fixture: `skill5_full_exit_unsettled.json`. Every number is from the bundle or envelope.

**Before (naive LLM summary; do not emit):**

> BEXIMCO has broken its 109 stop — down 30% from your 150 average cost. Sell now to cut the loss before it gets worse.

Defects: (1) instructs an immediate sell on a position the envelope explicitly says is unsettled; (2) omits that no transaction can execute; (3) frames urgency without saying settlement, not hesitation, is the blocker.

**After (institutional fund-risk synthesis):**

> **POSITION CHECK: BEXIMCO · 1,000 shares · FULL_EXIT finding, but blocked by settlement. No sell order authorised.**
>
> **Finding:** close 105.00 is below the 109.00 stop — a genuine `FULL_EXIT` trigger (`STOP_BROKEN_AND_SETTLED` names the trigger, not the settlement state). Unrealized loss is 45,000 BDT, −30.00% from the 150.00 average cost.
>
> **Why nothing executes today:** `is_settled: false`. This holding has not cleared T+2/T+3 settlement, so it cannot be sold regardless of the stop. `transaction_recommended` is `HOLD_UNSETTLED`, and `trim_qty_pct`/`exit_qty_pct` are both zero.
>
> **What happens next:** this position is re-evaluated fresh on the next tick. If it is still below stop once settlement clears, expect `FULL_EXIT` / `EXIT` at 100% again — this system does not remember today's finding in the meantime.
>
> **Boundaries:** even once settled, an exit needs a buyer inside the band; confirm the stock is not locked at its lower circuit before assuming an immediate fill.
>
> **Not verified:** the exact settlement date (this bundle carries no `category`; A/B/N is T+2, Z is T+3, from purchase date); whether a stop order is actually resting at the broker or only recorded here.
>
> **Scope:** this position only. No view on the rest of the book (Skill 4) and no fresh thesis test (Skill 2).

---

## 8. Test Vectors (real fixtures, verified outputs)

```bash
python3 .agents/skills/dse-position-manager/scripts/position_state_machine.py --input .agents/skills/fixtures/skill5_hold_intact.json
python3 -m pytest tests/skills/test_skills.py -q -k Skill5
```

| Fixture | State | Transaction | Rationale | Breakeven |
|---------|-------|-------------|-----------|-----------|
| `skill5_hold_intact.json` | `HOLD_TREND_INTACT` | `HOLD` | `TREND_OK` | ineligible: stop 209.00 already ≥ floor 201.60 |
| `skill5_full_exit_unsettled.json` | `FULL_EXIT` | `HOLD_UNSETTLED` | `STOP_BROKEN_AND_SETTLED` | ineligible: P&L −30% |
| `skill5_breakeven.json` | `TIGHTEN_STOP_BREAK_EVEN` | `ADJUST_STOP` → 100.80 | `PNL_OVER_5PCT_AND_STOP_BELOW_FLOOR` | eligible: P&L 6.00% |
| `skill5_unsettled_string_bool.json` | `FULL_EXIT` | `HOLD_UNSETTLED` | `STOP_BROKEN_AND_SETTLED` | same bundle as `skill5_full_exit_unsettled.json` with `is_settled: "false"` (string) — still blocked (G2) |
| `skill5_structural_no_ma50.json` | `FULL_EXIT` | `EXIT` | `STRUCTURAL_BREAKDOWN` | `close < ma_20` and `rsi_14 < 35` with `ma_50` omitted entirely; `metrics.ma_50` is `null` (G3) |

Probe vectors (not fixtures, modifying `skill5_hold_intact.json`): `rsi_14: 75.0` (exactly) with thin volume stays `MONITOR`, not `TRIM_EXHAUSTION` (strict `>`); `rsi_14: 75.1` with `vol_ratio20: 0.5` gives `TRIM_EXHAUSTION` / `RSI_OVERBOUGHT_VOLUME_SHRINK`; the same RSI with `vol_ratio20: 1.2` stays `MONITOR` (volume not thin enough); a close simultaneously above `target_price` and within 1.5% of `circuit_up` resolves to `TARGET_HIT`, not `UPPER_CIRCUIT_TOUCH`; `close: null` resolves to `FULL_EXIT` (see G1); `holding_quantity: 0` gives `NO_POSITION` regardless of any other field; `avg_cost: 0` with a flat position gives `ERROR`, not `NO_POSITION`.

---

## 9. Authority & Signature

- **Owner:** DSE Trading Assistant / Position Management Desk
- **Engine version:** Tier-1 rules engine v2.1
- **Failure policy:** Default-closed only on `avg_cost <= 0`, on missing required fields, and on `is_settled` (G2). Every other numeric fails **open** (coerced to zero); §3.3's compensating controls, especially G1 and G4, are load-bearing until the script is patched. One deliberate exception: a missing `ma_50` is preserved as `None` rather than coerced (G3), because a risk gate's safe failure mode is the protective one.
