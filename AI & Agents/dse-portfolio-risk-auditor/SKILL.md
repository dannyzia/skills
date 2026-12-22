---
name: dse-portfolio-risk-auditor
description: Deterministic portfolio admission audit for the DSE Trading Assistant. Runs sector concentration (look-through, includes the candidate), single-security weight, cash-liquidity floor, a 10% BSEC-style margin stress test, and settlement-aware exposure, then returns a recommended size in BDT (zero on any reject) plus reject_reasons and warnings. Internal risk-policy constants only; not BSEC-mandated figures.
version: "1.1.0"
tags: ["dse", "trading", "portfolio", "risk", "sector-concentration", "margin-stress", "sizing"]
---

# DSE Portfolio Risk Auditor (Skill 4 of 6)

> **Governing principle:** A thesis that clears Skills 1 to 3 still has to fit in the portfolio. This skill answers one question only: how much of this name, if any, can the book absorb right now, before compliance publishes a size.

**Document status.** v1.1.1, 2026-09-29. Verified by executing `scripts/portfolio_auditor.py` against the 3 Skill-4 fixtures and 10+ probe inputs. v1.1.1 reflects plan 0020 Phase 2, which changed `single_security_weight` and `compute_recommended_size` to net against existing holdings (G1) and added breakdown fields to the audit block. No other audit, threshold or reject reason is affected.

**v1.0 discrepancy carried forward from the task brief:** the brief describes a `recommended_size_bdt` that "downsizes to what would pass" a margin stress test. The script does not do this: on **any** reject reason — sector, single-name, cash or margin — `recommended_size_bdt` is forced to exactly `0`. There is no proportional downsize. §3.1 and §3.3 (G4) state this precisely.

---

## 0. Runtime invariants

1. **This script is coercive, not crash-prone.** Every numeric goes through a `_f()` helper: `null`, missing, non-numeric strings and `NaN` all become `0.0` silently — nothing raises. A typo'd `proposed_size_bdt: "150,000"` becomes `0.0` and the candidate audits as if no size were requested at all. This is the opposite failure mode from Skills 1 and 2, which can crash on `null`. Validate types on the way in; do not rely on the script to reject bad data.
2. **Missing-field checks are shallow and singular.** Only three top-level keys are checked for presence — `portfolio_nav_bdt`, `holdings`, `cash_buffer_bdt` — one at a time, so a bundle missing more than one returns only the first name found, not a list. `regime`, `margin_used_bdt` and `candidate` are never required; their absence is silently defaulted (§2).
3. **Sizing is binary, not proportional.** `recommended_size_bdt` is either `min(requested, 12% of NAV − what is already held in the same ticker)` (if nothing rejects) or exactly `0` (if anything rejects). It never shrinks a candidate to the largest size that *would* pass every audit.
4. **Both concentration checks are look-through.** Sector concentration sums every holding in the same sector plus the candidate. Single-security weight sums every holding of the same `code` (matched case-insensitively) plus the candidate — the 12% cap bounds a *position*, not an order (§3.3, G1).
5. **Tighten, never loosen.** The AI layer may add caveats. It may never raise `recommended_size_bdt`, clear a `reject_reasons` entry, or override `margin_call_risk`.

---

## 1. Capabilities & Triggers

**Invoke** after Skills 1 to 3 clear a BUY candidate, before publishing a size; whenever a user asks "how much can I put into X?", "am I overweight this sector?", "would this survive a 10% drop?"; and on every portfolio rebalance review.

**Trigger phrases:** "Size this position", "Check my sector exposure", "Stress-test the portfolio if the market drops", "Can I afford to add to GP?"

Missing `portfolio_nav_bdt`, `holdings` or `cash_buffer_bdt` returns `{"status": "ERROR", "reasons": ["MISSING_FIELDS:<name>"]}` with no `audits` block. `portfolio_nav_bdt <= 0`, `cash_buffer_bdt < 0`, or `cash_buffer_bdt > portfolio_nav_bdt` return a distinct `ERROR` (`NAV_INVALID`, `CASH_NEGATIVE`, `CASH_GT_NAV`).

---

## 2. Input Contract

```json
{
  "as_of_date": "2026-09-25",
  "regime": "SIDEWAYS",
  "portfolio_nav_bdt": 1500000,
  "cash_buffer_bdt": 225000,
  "margin_used_bdt": 0,
  "holdings": [
    {"code": "SQURPHARMA", "sector": "Pharmaceuticals", "value_bdt": 250000, "is_settled": true},
    {"code": "GP", "sector": "Telecommunication", "value_bdt": 90000, "is_settled": true}
  ],
  "candidate": {"code": "RENATA", "sector": "Pharmaceuticals", "proposed_size_bdt": 150000, "pe": 22.4}
}
```

| Field | Type | Required | Handling |
|-------|------|----------|----------|
| `portfolio_nav_bdt` | number | **yes** | Denominator for every percentage. `<= 0` is an error. |
| `holdings` | array | **yes** (key must exist) | `null` or `[]` is valid and safe (`for h in holdings or []`). Each item: `code`, `sector` (defaults `"UNCLASSIFIED"` if absent, uppercased), `value_bdt`, `is_settled` (defaults `true` if absent — an *omitted* `is_settled` reads as settled). |
| `cash_buffer_bdt` | number | **yes** (key must exist) | `< 0` or `> portfolio_nav_bdt` is an error. |
| `regime` | string | no | Default `"SIDEWAYS"`. Any value outside `{BULL, SIDEWAYS, BEAR}` is **silently coerced** to `SIDEWAYS` — no warning. |
| `margin_used_bdt` | number | no | Default `0`. Drives the cash floor and the stress-test branch. |
| `candidate` | object | no | Default `{}` (treated as "no candidate"; every candidate-derived field is then `0`/`null`). `proposed_size_bdt`, `sector`, `code`, `pe`. **`pe` is echoed only — never checked against the 40.0 margin-eligibility threshold.** That enforcement lives in Skill 1. |

---

## 3. Deterministic Pre-Execution

```bash
python3 .agents/skills/dse-portfolio-risk-auditor/scripts/portfolio_auditor.py --input portfolio.json
cat portfolio.json | python3 .agents/skills/dse-portfolio-risk-auditor/scripts/portfolio_auditor.py
```

Stdlib only: `argparse`, `json`, `sys`.

### 3.1 The five audits exactly as implemented

**A. Sector concentration.** `by_sector[SECTOR] = Σ(holdings.value_bdt in that sector) + candidate.proposed_size_bdt (if same sector)`, keys upper-cased. `REJECT` if the **worst** sector's share of NAV exceeds 25.0% (strict; exactly 25.0% passes). Reports only the single worst-offending sector, even if several exceed the cap.

**B. Single-security weight.** `existing = Σ(holdings.value_bdt where holdings.code == candidate.code)`, `combined = existing + candidate.proposed_size_bdt`, `weight_pct = combined / NAV × 100`. `REJECT` above 12.0% (strict). The block also reports `code`, `existing_value_bdt`, `proposed_size_bdt` and `combined_value_bdt`, and a rejecting `reason` names both components. Since plan 0020 Phase 2 a top-up is audited on the resulting position, not the increment (§3.3, G1).

**C. Cash liquidity.** `cash_pct = cash_buffer_bdt / NAV × 100`. Floor is 15.0%, raised to 25.0% **only** when `regime == "BEAR"` **and** `margin_used_bdt > 0`. Any margin use in BULL or SIDEWAYS, or any BEAR exposure without margin, keeps the 15.0% floor. `REJECT` below the floor (strict).

**D. Margin stress test.** Always models a 10.0% market-wide decline on `Σholdings.value_bdt + candidate.proposed_size_bdt` (this pre-decline sum is `exposure_pre_bdt`; it is **not** reduced by `cash_buffer_bdt`).
- **Cash account** (`margin_used_bdt <= 0`): `status: "PASS"` unconditionally; `equity_maintenance_required_bdt: 0`; `surplus_bdt = marked_nav_bdt` (the post-shock exposure).
- **Margin account** (`margin_used_bdt > 0`): `equity_pre_bdt = NAV − margin_used_bdt`; `marked_nav_bdt = exposure_pre_bdt × 0.90`; `equity_maintenance_required_bdt = marked_nav_bdt × 0.25`; `surplus_bdt = equity_pre_bdt − maintenance`. `status: "MARGIN_CALL_RISK"` if `surplus_bdt < 0`, else `"PASS"`.
- The `0.25` maintenance-equity floor and the `0.10` stress magnitude are **project-chosen constants**, not the current BSEC margin-call thresholds (Skill 1 §6.3 states those: notice below 50% equity-to-financing, forced liquidation without notice below 25%). Do not conflate the two 25% figures; they measure different things on different bases.

**E. Settlement-aware exposure.** `unsettled_pct = Σ(value_bdt where is_settled is falsy) / NAV × 100`. `WARN` (never blocks) above 30.0%. Since `is_settled` defaults to `true` when the key is absent, an incomplete holdings feed silently reads as fully settled.

**Recommendation and rejection.**
```
recommended_size_bdt = min(candidate.proposed_size_bdt, NAV × 0.12)
if any of {sector REJECT, single-name REJECT, cash REJECT, margin_stress "MARGIN_CALL_RISK"}:
    recommended_size_bdt = 0
    recommended_size_pct = 0
```
`settlement_aware_exposure` never forces a zero. `reject_reasons` collects the reason string from each rejecting audit (not from settlement, which goes to `warnings` instead).

### 3.2 Envelope

Real output for `fixtures/skill4_sector_over.json` (candidate RENATA, Pharmaceuticals, 150,000 BDT into a book already 38.67% Pharmaceuticals-heavy):

```json
{
  "status": "OK", "regime": "SIDEWAYS", "nav_bdt": 1500000.0,
  "cash_buffer_pct": 15.0,
  "candidate": {"proposed_size_bdt": 150000.0, "size_pct_of_nav": 10.0, "single_security_weight_pct": 10.0, "sector_post_add_pct": 38.67, "pe": 22.4},
  "audits": {
    "sector_concentration": {"status": "REJECT", "concentration_pct": 38.67, "by_sector": {"PHARMACEUTICALS": 580000.0, "TELECOMMUNICATION": 90000.0}, "offending_sector": "PHARMACEUTICALS", "reason": "SECTOR_OVER_25_PCT: PHARMACEUTICALS 38.67% > 25.0%"},
    "single_security_weight": {"status": "PASS", "code": "RENATA", "existing_value_bdt": 0, "proposed_size_bdt": 150000.0, "combined_value_bdt": 150000.0, "weight_pct": 10.0, "limit_pct": 12.0, "reason": "OK"},
    "cash_liquidity": {"status": "PASS", "cash_pct": 15.0, "min_required_pct": 15.0},
    "margin_stress_test": {"status": "PASS", "broker_style": "cash_account", "surplus_bdt": 603000.0},
    "settlement_aware_exposure": {"status": "PASS", "unsettled_pct": 0.0}
  },
  "recommended_size_bdt": 0.0, "recommended_size_pct": 0.0,
  "reject_reasons": ["SECTOR_OVER_25_PCT: PHARMACEUTICALS 38.67% > 25.0%"],
  "warnings": []
}
```

Note: `size_pct_of_nav` (10.0%, informational — what was asked for) and `single_security_weight_pct` (also 10.0% here, because RENATA is a brand-new name with no existing holding) are computed from different things and normally differ: `size_pct_of_nav` is the *order*, `single_security_weight_pct` is the *resulting position* netted against any existing holding in the same ticker. On a top-up the second is strictly larger.

Error envelope: `{"status": "ERROR", "reasons": ["MISSING_FIELDS:<one field>"] or ["NAV_INVALID (<=0)"] or ["CASH_GT_NAV (impossible)"] or ["CASH_NEGATIVE"] or ["PARSE_ERROR: ..."]}`.

### 3.3 Gap register (verified 2026-09-28 by direct source inspection and execution)

A row marked **Closed by plan 0020** was a live defect in the script itself, fixed at the source; its compensating control is retained as redundant defence-in-depth rather than as the only defence. The remaining rows are script behaviours that are still open.

| ID | Verified behaviour | Failure mode | Compensating control |
|----|--------------------|--------------|----------------------|
| G1 | **Closed by plan 0020 (Phase 2, 2026-09-29).** *Previously:* `single_security_weight` read only `candidate.proposed_size_bdt` and never looked at `holdings` for a matching `code`, so adding 100,000 BDT to a ticker already held at 200,000 BDT in a 1,000,000 NAV book audited as a 10% increment and passed — leaving a 30% position that the 12% cap was never tested against. *Now:* the cap is audited against `existing + proposed` for the same ticker (`code` matched case-insensitively, mirroring the sector map's own upper-casing), the `reason` string names both components, and `recommended_size_bdt` subtracts the existing holding from the room left under the cap before recommending any top-up. | *(historical)* The 12% cap was enforceable only for a brand-new name; a top-up could silently breach it. | **Now redundant defence-in-depth:** the envelope itself carries `existing_value_bdt`, `proposed_size_bdt`, `combined_value_bdt` and the combined `weight_pct`, so the look-through no longer has to be reconstructed by the AI layer. |
| G2 | Every numeric is coerced through `_f()`: `null`, absent, or a non-numeric string (`"150,000"`, `"abc"`) all become `0.0` with no error, no warning. | A malformed `proposed_size_bdt` reads as "no candidate requested" and clears every audit trivially. | Validate that every numeric the bundle builder emits actually parses as a number before calling this script; a `0` in the response for a field that should be large is a red flag, not a clean result. |
| G3 | `regime` outside `{BULL, SIDEWAYS, BEAR}` (a typo, a new regime label) is silently remapped to `SIDEWAYS`, so the 25% BEAR-plus-margin cash floor can never engage from a mistyped regime. | A genuine bear-market-plus-margin book runs on the lower 15% floor by accident. | AI layer validates `regime` is one of the three exact strings before calling the script; treat any other value as a data-pipeline defect, not a valid input. |
| G4 | `recommended_size_bdt` is binary: the full `min(requested, 12%·NAV)` or exactly `0`. There is no partial downsize to "the largest size that clears every audit." | A candidate that fails sector concentration by one percentage point gets zero, not a trimmed size — even though a smaller add might pass. | If the only rejection is `SECTOR_OVER_25_PCT`, the AI layer may compute and *propose* (not assert as script output) a smaller size — `(0.25 × NAV − current_sector_value)`, floored at 0 — clearly labelled as an AI-computed suggestion, not a script result. |
| G5 | `margin_stress_test`'s `exposure_pre_bdt` sums `holdings.value_bdt` plus the candidate; it does **not** subtract `cash_buffer_bdt`. The 10% decline is applied only to security exposure, matching a "stocks down, cash flat" scenario, but the field name `marked_nav_bdt` reads as if it were the whole portfolio NAV. | A narrative could quote `marked_nav_bdt` as "portfolio NAV after the shock" and overstate the drawdown or its floor relative to cash on hand. | State explicitly that `marked_nav_bdt` is marked **security exposure**, not portfolio NAV; cash is unaffected by the stress test by construction. |
| G6 | `candidate.pe` is carried through the envelope and never tested. The 40.0 BSEC margin-eligibility screen is enforced only in Skill 1. | A narrative could imply this skill validated margin eligibility because `pe` is present in its output. | Never cite `candidate.pe` from this envelope as evidence of margin eligibility. Cite Skill 1's `MARGIN_INELIGIBLE` warning instead. |
| G7 | An `is_settled` key omitted from a holding (not `false`, simply absent) defaults to `true`. | A data feed that drops the field for older records reads as fully settled, understating `unsettled_pct`. | Treat an absent `is_settled` per holding as unknown, not settled, until confirmed. |
| G8 | Only the single worst sector is named in `reason`/`offending_sector`, even when more than one sector is simultaneously over 25%. | A multi-sector breach is under-reported. | Read the full `by_sector` map, not just `offending_sector`, when more than one sector could plausibly be over the cap. |

---

## 4. Reasoning Rubric (AI layer, post-script)

1. **Validate transport** (exit 0, JSON parses, `status == "OK"`). Otherwise treat as blocked.
2. **Apply G2 and G3 before trusting any `PASS`.** G1's look-through is now done by the script itself: `single_security_weight.weight_pct` is already the *combined* weight, not the increment — do not recompute it, and do not read it as an order size.
3. **State the outcome plainly.** `recommended_size_bdt > 0` and empty `reject_reasons`: size is cleared as computed, cite it exactly. `recommended_size_bdt == 0`: no size is cleared; name every entry in `reject_reasons`, and do not imply a smaller size would automatically work without saying so is your own estimate (G4).
4. **Surface `warnings` (settlement) every time**, even on a clean pass; unsettled exposure above 30% constrains what else can be bought even when this candidate is fine.
5. **Distinguish `marked_nav_bdt` from portfolio NAV** (G5) in every stress-test mention.
6. **Never cite `candidate.pe` as a margin-eligibility check** (G6); defer to Skill 1.
7. **Cite numbers verbatim** from `audits` and top-level fields. Never recompute a percentage the envelope already reports.
8. **State scope:** portfolio admission only. Not a re-audit of Skills 1 to 3, not a timing signal.

---

## 5. High-Trust Output Protocol

- **Known facts:** every value in `holdings`, `candidate`, and `audits`.
- **Working assumptions (label them):** `holdings[].value_bdt` is a current mark, not a cost basis; `regime` reflects a house call made elsewhere, not something this script derives; the 10% stress magnitude and 25% maintenance floor are this project's own conservative constants, not a live regulatory figure (Skill 1 §6.3 has the actual BSEC thresholds).
- **Invalidates the result:** any fill since the snapshot, a price move large enough to change sector or single-name weights, a regime change, a new margin draw-down.
- **Missing information (state it):** the broker's actual maintenance-margin schedule (which may sit above the regulatory floor), correlation between the candidate's sector and the rest of the book beyond simple concentration, and whether `holdings[].value_bdt` marks are same-day.

---

## 6. DSE Market Microstructure & Regulatory Context

Dated 2026-09-28; verify before quoting.

- **Every numeric limit in this skill is internal risk policy, not a DSE or BSEC rule:** the 25% sector cap, the 12% single-security cap, the 15%/25% cash floors, the 10% stress magnitude, and the 25% maintenance-equity assumption. Do not attribute any of them to BSEC.
- **The actual BSEC (Margin) Rules, 2025, as amended and gazetted mid-August 2026** (per Skill 1 §6.3): margin-eligible names are category A/B with P/E up to 40 (Z, N, G, and SME/ATB/OTC excluded); prior notice below 50% equity-to-financing; liquidation without notice below 25% equity-to-financing; press-reported margin loan ratio 1:1. This skill's stress test uses a different 25% (a modelling assumption about required maintenance equity as a percentage of *marked exposure*, not the regulator's equity-to-financing ratio) and does not implement the regulator's notice/liquidation mechanics at all — it is a house early-warning check, not a compliance simulation of the actual forced-liquidation trigger.
- **Settlement and sector concentration interact.** Categories A, B and N settle T+2, Z settles T+3 (Skill 1 §6.2). An unsettled holding (`is_settled: false`) still counts fully toward sector and single-name exposure here — it just cannot be sold to free up room, which is exactly what `settlement_aware_exposure` is warning about when it fires.
- **Why 10% and not the day's actual circuit band.** DSE circuit bands are set and changed by the exchange or regulator (Skill 1 §6.1) and are typically narrower than 10% in one session for an established name; a 10% shock approximates a multi-session or gap move, not a single day's circuit-limited range. It is a stress scenario, not a live band.
- **No naked shorting.** `AGENTS.md` records short selling as illegal on DSE. This skill only sizes long candidates; there is no short-side audit to run.

---

## 7. Institutional Narrative Exemplar

Real fixture: `skill4_sector_over.json`. Every number is from the bundle or envelope.

**Before (naive LLM summary; do not emit):**

> Your portfolio has room for RENATA — only 10% of NAV, well under any reasonable single-position limit, and the stress test came back clean. Go ahead with the full 150,000 BDT.

Defects: (1) ignores the sector `REJECT` entirely; (2) treats the single-name PASS as sufficient on its own; (3) "stress test came back clean" describes the cash-account no-margin path, not a genuine survival test of the concentrated book; (4) recommends the full requested size when the script returned zero.

**After (institutional fund-risk synthesis):**

> **PORTFOLIO AUDIT: RENATA · candidate 150,000 BDT · Recommended size: 0 BDT. Not cleared.**
>
> **Why:** adding RENATA pushes Pharmaceuticals to 38.67% of NAV (580,000 of 1,500,000 BDT, against SQURPHARMA and BEXIMCO already held) — `SECTOR_OVER_25_PCT`, more than 13 points over the 25% policy cap. This is a policy limit set by this book's own risk rules, not a BSEC requirement.
>
> **What passed, for completeness:** single-security weight would be 10.0% (under the 12% cap); cash sits at 15.0% (meets the 15% floor for a SIDEWAYS, no-margin book); the stress test is a cash-account pass with a 603,000 BDT surplus after a modelled 10% decline, because no margin is in use — that number describes the whole book surviving a shock, not RENATA in isolation.
>
> **What would clear it:** either trimming an existing Pharmaceuticals holding so the sector share falls back under 25% before adding RENATA, or taking a smaller RENATA size sized to the remaining sector headroom — a number this skill does not compute and the AI layer has not calculated here.
>
> **Not verified:** whether RENATA is margin-eligible under the current BSEC rules (this skill echoes its P/E, 22.4, but does not test it — see Skill 1); whether the existing Pharmaceuticals holdings are settled (`settlement_aware_exposure` shows 0% unsettled here, so yes); the freshness of the 1,500,000 BDT NAV figure.
>
> **Scope:** portfolio admission only. This does not re-open whether RENATA is a good BUY on its own merits (Skills 1 to 3).

---

## 8. Test Vectors (real fixtures, verified outputs)

```bash
python3 .agents/skills/dse-portfolio-risk-auditor/scripts/portfolio_auditor.py --input .agents/skills/fixtures/skill4_all_clean.json
python3 -m pytest tests/skills/test_skills.py -q -k Skill4
```

| Fixture | Setup | Result |
|---------|-------|--------|
| `skill4_sector_over.json` | 4-sector book, Pharma already 38.67% with holdings alone, candidate RENATA (Pharma, 150k) | `sector_concentration REJECT` (38.67% > 25%); `recommended_size_bdt: 0` |
| `skill4_all_clean.json` | 4 sectors evenly split, 20% cash, candidate in a 5th sector (Engineering, 150k, PE 11.0) | Every audit `PASS`; `recommended_size_bdt: 150000` (full request, under both caps) |
| `skill4_topup_breach.json` | 5 sectors, candidate `A` is already held at 200,000 BDT (Conglomerate, otherwise under the sector cap) and proposes a further 100,000 BDT | `single_security_weight REJECT` (200,000 + 100,000 = 300,000 = 20.0% of a 1,500,000 NAV > 12%); `recommended_size_bdt: 0`. Audits the *position*, not the increment (G1). |

Probe vectors (not fixtures): a margin-account book (NAV 1,000,000; margin used 700,000; exposure 1,000,000) stress-tests to `equity_pre_bdt 300,000`, `marked_nav_bdt 900,000` (10% decline), `equity_maintenance_required_bdt 225,000` (25% of marked), `surplus_bdt 75,000`, `status: "PASS"` — a genuinely tight but passing result; cash at 5% of NAV in the same scenario separately fails `CASH_BELOW_FLOOR` (5.00% < 15.0%) since BULL-regime margin use does not raise the floor to 25% (only BEAR does). `holdings: null` and `holdings: []` are both handled safely (treated as no existing positions). `regime: "EUPHORIA"` silently becomes `"SIDEWAYS"`.

---

## 9. Authority & Signature

- **Owner:** DSE Trading Assistant / Risk Desk
- **Engine version:** Tier-1 rules engine v2.1
- **Failure policy:** Default-closed at the orchestrator for missing top-level fields and parse errors. The script fails **open** on bad numerics (coerced to zero, not rejected) and on the single-name look-through (G1); the compensating controls in §3.3 exist to close both until the script is patched.
