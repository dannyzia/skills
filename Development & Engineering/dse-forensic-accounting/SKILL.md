---
name: dse-forensic-accounting
description: Snapshot forensic screen for a DSE security. Runs five deterministic sub-audits (snapshot Piotroski-style proxy score, Altman X4 solvency proxy, cash-flow earnings quality, sponsor/institutional ownership, valuation bands) from the live fundamentals feed and returns FUNDAMENTAL_BACKED, FUNDAMENTAL_NEUTRAL or FUNDAMENTAL_DISTRESS_RISK. It never fabricates the year-over-year fields the feed lacks.
version: "1.1.0"
tags: ["dse", "trading", "forensic-accounting", "earnings-quality", "solvency", "sponsor-audit"]
---

# DSE Forensic Accounting (Skill 3 of 6)

> **Governing principle:** Reported earnings are a claim; cash is evidence. This skill tests the claim against what the live feed can support, and says loudly which tests it could not run.

**Document status.** v1.1.1, 2026-09-29. Verified by executing `scripts/piotroski_altman.py` against the 3 Skill-3 fixtures and 15+ probe inputs. v1.1.0 documented the script byte-identical to the repository original; v1.1.1 reflects plan 0020 Phase 5, which changed the `piotroski` block's reporting fields only (G1). No disposition or reject reason is affected.

**v1.0 discrepancies found and corrected here:** (a) v1.0 described five computable Piotroski components and score bands up to 5; the script scores **three** (F1, F4, F5) and — since plan 0020 Phase 5 — reports `score_computed_out_of: 3` with no 9-point normalisation. (b) v1.0 said two or more red flags are needed for `FUNDAMENTAL_DISTRESS_RISK`; a single `CASH_FLOW_RED_FLAG` or `ALTMAN_DISTRESS_PROXY` is enough. (c) The v1.0 CFO/earnings divergence threshold was 0.7; the script uses 0.30 and adds a non-scoring `CFO_TO_NI_BELOW_PARITY` band. (d) A v1.0 test vector expected `score_observed >= 4` for the weak-sponsor case; the script returns 3.

---

## 0. Runtime invariants

1. **Coercion, not crash.** Unlike Skills 1 and 2, this script converts `null`, `NaN` and non-numeric values to `0.0` (`_f()`), so bad data does not stop it; it *changes the answer* (G4). Still treat a non-zero exit code or unparseable stdout as blocked. A JSON array or scalar at top level is not handled and will crash.
2. **This is not a Piotroski F-Score and not an Altman Z-score.** It is a labelled snapshot proxy (§3.3, G1 and G3). No narrative may use either name for these outputs without the word "proxy".
3. **Deferred means deferred.** Fields the feed does not carry are listed in `deferred_components`, never estimated.
4. **Fundamentals only.** No timing, no compliance (Skill 1), no sizing (Skill 4).
5. **Tighten, never loosen.** The AI layer may add caveats and downgrade language. It may not change a disposition or recompute a metric.

---

## 1. Capabilities & Triggers

**Invoke** after Skill 2 for any BUY candidate; whenever the user asks "is this company sound?", "is the profit real?", "who owns it?"; and before any recommendation that would support a margin-financed position.

**Trigger phrases:** "Check the fundamentals of BEXIMCO", "Is this earnings growth backed by cash?", "Screen my watchlist for distress", "Forensic audit".

Missing required fields return `status: "ERROR"` with `reasons: ["MISSING_FIELDS:..."]`.

---

## 2. Input Contract

```json
{
  "ticker": "EARN_NO_CASH",
  "as_of_date": "2026-09-25",
  "nocfps": -2.5,
  "eps": 4.0,
  "pe": 18.0,
  "price_nav": 2.5,
  "debt_to_equity": 0.8,
  "director_pct": 22.0,
  "institute_pct": 8.0,
  "close": 72.0
}
```

| Field | Type | Required | Handling |
|-------|------|----------|----------|
| `ticker` | string | yes | Echoed. |
| `nocfps` | number | yes (presence) | Net operating cash flow per share, BDT. `null` becomes `0.0`. |
| `debt_to_equity` | number | yes (presence) | Used both as the F5 leverage test and, inverted, as the X4 proxy. Its definition (total liabilities vs. borrowings) is not in the feed. |
| `director_pct`, `institute_pct` | number | yes (presence) | Percent of shares held by directors/sponsors and by institutions. The shareholding as-of date is not in the bundle. |
| `pe`, `price_nav` | number | yes (presence) | Valuation bands and EPS imputation. |
| `eps` | number | optional | If absent and `close` and a positive `pe` exist, EPS is imputed as `close / pe`. |
| `close` | number | optional | Used only for EPS imputation. |
| `as_of_date` | string | optional | Echoed; not validated. |

---

## 3. Deterministic Pre-Execution

```bash
python3 .agents/skills/dse-forensic-accounting/scripts/piotroski_altman.py --input fundamentals.json
cat fundamentals.json | python3 .agents/skills/dse-forensic-accounting/scripts/piotroski_altman.py
```

Stdlib only: `argparse`, `json`, `sys`.

### 3.1 Sub-audits exactly as implemented

**A. Snapshot proxy score (`piotroski`).** Three points are scored:

| Component | Point when | What it really tests |
|-----------|-----------|----------------------|
| `F1_ROA_positive_proxy` | `nocfps > 0` | Cash flow per share is positive (not ROA). |
| `F4_accruals_proxy` | `nocfps >= 5.0` BDT | An absolute per-share cash-flow level (not an accrual test; scale-dependent). |
| `F5_low_leverage` | `debt_to_equity < 0.5` | A leverage level (not the Piotroski change in leverage). |

`score_observed` therefore ranges 0 to 3, reported as `score_computed_out_of: 3`. There is deliberately **no** normalised-to-9 field: these three proxies are not a representative sample of the other six canonical tests, so no linear rescaling of them is honest (G1). `deferred_components` lists six ids: `F2_CFO_gt_NI` (covered by sub-audit C, not scored), `F3_ROA_change_YoY`, `F6_current_ratio_change`, `F7_no_dilution`, `F8_gross_margin_trend`, `F9_asset_turnover_trend`. The label emitted is `SNAPSHOT_PARTIAL_PIOTROSKI` (it was misspelled `SNAPSHOT_PARTIAL_PIORTOWSKI` before plan 0020 Phase 5).

**B. Altman X4 proxy (`altman`).** `X4 = 1 / debt_to_equity`. Verdict `LIKELY_SOLVENT` when `X4 > 2.89`; `POSSIBLE_DISTRESS_SIGNAL` when `X4 < 1.81`; else `GREY_ZONE`. `debt_to_equity < 0` gives `POSSIBLE_DISTRESS_SIGNAL` with `x4_book_to_liabilities: null` and a `data_quality_flag`; `debt_to_equity == 0` gives `LIKELY_SOLVENT` with `"infinite"`. `x4_component_only` is always `true`.

**C. Cash-flow quality (`cash_flow_quality`).** EPS comes from `eps`, else `close / pe` (`eps_source`: `bundle`, `imputed_from_close_over_pe`, `unavailable`).

| Condition | Flag |
|-----------|------|
| EPS > 0 and `nocfps > 0` and ratio `< 0.30` | `CFO_TO_NI_DIVERGENCE` (scores as a red flag) |
| ratio `>= 0.30` and `< 1.0` | `CFO_TO_NI_BELOW_PARITY` (**does not** score) |
| ratio `>= 1.0` | `CFO_QUALITY_HIGH` |
| EPS > 0 and `nocfps <= 0` | `EARNINGS_NO_CASH` (scores) |
| EPS <= 0 and `nocfps > 0` | `LOSS_MAKER_WITH_CASH` (does **not** score) |
| EPS <= 0 and `nocfps <= 0` | `LOSS_MAKER_NO_CASH` (scores) |
| `nocfps < 0` | also `NEGATIVE_CFO` (scores) |
| no `eps`, and no positive `pe` or no `close` | `EPS_AND_PE_UNAVAILABLE` (does **not** score) |
| none of the above | `NO_CASH_QUALITY_RED_FLAGS` |

`cfo_to_ni_ratio = nocfps / EPS`, `null` when not computed.

**D. Sponsor audit (`sponsor_audit`).** `DIRECTOR_OWNERSHIP_LOW` (below 30.0) or `DIRECTOR_OWNERSHIP_ADEQUATE`; `INSTITUTIONAL_HIGH_CONVICTION` (`>= 25.0`) or `INSTITUTIONAL_THIN_FLOOR` (`< 10.0`); combined stake is clamped at 100 with `DATA_QUALITY_FLAG` inside this block only; `SPONSOR_FLOOR_WEAK` (`< 40.0`) or `SPONSOR_FLOOR_SOLID`.

**E. Valuation screen (`valuation_screen`).** P/E notes: `PE_NON_POSITIVE`, `DEEP_VALUE_PE` (`<= 15`), `REASONABLE_PE` (`<= 25`), `GROWTHY_PE` (`<= 40`), `GROWTHY_EXPENSIVE` (`> 40`). P/NAV notes: `PRICE_NAV_INVALID`, `BELOW_BOOK` (`<= 1.0`), `REASONABLE_BOOK_PREMIUM` (`<= 3.0`), `PREMIUM_TO_BOOK`. **Valuation never affects the disposition** (verified: P/E 48 still returns `FUNDAMENTAL_BACKED`).

**Red flags → disposition.** `red_flags` may contain: `PIOTROSKI_WEAK` (`score_observed <= 1`), `ALTMAN_DISTRESS_PROXY`, `CASH_FLOW_RED_FLAG` (any of `EARNINGS_NO_CASH`, `CFO_TO_NI_DIVERGENCE`, `NEGATIVE_CFO`, `LOSS_MAKER_NO_CASH`), `SPONSOR_WEAK` (**both** `DIRECTOR_OWNERSHIP_LOW` and `SPONSOR_FLOOR_WEAK`).

| Disposition | Rule |
|-------------|------|
| `FUNDAMENTAL_BACKED` | no red flags |
| `FUNDAMENTAL_NEUTRAL` | exactly one red flag, and it is `PIOTROSKI_WEAK` or `SPONSOR_WEAK` |
| `FUNDAMENTAL_DISTRESS_RISK` | every other case: two or more flags, or a single `CASH_FLOW_RED_FLAG` or `ALTMAN_DISTRESS_PROXY` |

### 3.2 Envelope

Top-level keys: `status`, `ticker`, `as_of_date`, `piotroski`, `altman`, `cash_flow_quality`, `sponsor_audit`, `valuation_screen`, `red_flags`, `disposition`. Error envelope: `{"status": "ERROR", "reasons": ["MISSING_FIELDS:..." or "PARSE_ERROR: ..."]}` (no `disposition`).

Real output for `fixtures/skill3_earnings_no_cash.json` (abridged only by removing repeated `warning` strings):

```json
{
  "status": "OK", "ticker": "EARN_NO_CASH", "as_of_date": "2026-09-25",
  "piotroski": {
    "score_observed": 0, "score_computed_out_of": 3,
    "components": {
      "F1_ROA_positive_proxy": {"value": -2.5, "score": 0, "basis": "nocfps>0"},
      "F4_accruals_proxy": {"value": -2.5, "score": 0, "basis": "nocfps>=5.0 BDT"},
      "F5_low_leverage": {"value": 0.8, "score": 0, "basis": "debt_to_equity<0.50"}
    },
    "deferred_components": ["F2_CFO_gt_NI", "F3_ROA_change_YoY", "F6_current_ratio_change", "F7_no_dilution", "F8_gross_margin_trend", "F9_asset_turnover_trend"],
    "label": "SNAPSHOT_PARTIAL_PIOTROSKI"
  },
  "altman": {"x4_book_to_liabilities": 1.25, "x4_component_only": true, "safe_zone_threshold": 2.89, "distress_zone_threshold": 1.81, "verdict": "POSSIBLE_DISTRESS_SIGNAL"},
  "cash_flow_quality": {
    "nocfps": -2.5, "eps_implied": 4.0, "eps_source": "bundle", "cfo_to_ni_ratio": null,
    "flags": ["EARNINGS_NO_CASH: Reported EPS positive but CFO/share non-positive. Classic accruals red flag.", "NEGATIVE_CFO: Operating cash flow per share is negative."]
  },
  "sponsor_audit": {
    "director_pct": 22.0, "institute_pct": 8.0, "combined_sponsor_floor_pct": 30.0,
    "flags": ["DIRECTOR_OWNERSHIP_LOW: director_pct=22.0% below 30% BSEC board-minimum ownership guidance.", "INSTITUTIONAL_THIN_FLOOR: institute_pct=8.0% below 10%; thin liquidity buffer.", "SPONSOR_FLOOR_WEAK: combined director+inst=30.0% < 40%."]
  },
  "valuation_screen": {"pe": 18.0, "price_nav": 2.5, "notes": ["REASONABLE_PE: PE in 15-25 fair-value band.", "REASONABLE_BOOK_PREMIUM: P/NAV in 1.0-3.0 band."]},
  "red_flags": ["PIOTROSKI_WEAK", "ALTMAN_DISTRESS_PROXY", "CASH_FLOW_RED_FLAG", "SPONSOR_WEAK"],
  "disposition": "FUNDAMENTAL_DISTRESS_RISK"
}
```

(In the real envelope `deferred_components` entries are objects `{"id": ..., "reason": ...}`, and `piotroski` and `altman` each carry a `warning` string.)

### 3.3 Gap register (verified 2026-09-28)

A row marked **Closed by plan 0020** was a live defect in the script itself, fixed at the source; its compensating control is retained as redundant defence-in-depth rather than as the only defence. The remaining rows are script behaviours that are still open.

| ID | Verified behaviour | Failure mode | Compensating control |
|----|--------------------|--------------|----------------------|
| G1 | **Closed by plan 0020 (Phase 5, 2026-09-29).** *Previously:* only 3 of 9 tests are scored, on proxies; `score_computed_out_of` said 5; `score_normalized_to_9` multiplied by 1.8 (a perfect 3 read 5.4); the label was misspelled `SNAPSHOT_PARTIAL_PIORTOWSKI`; the warning said "4/9 deferred" while listing six ids. *Now:* `score_computed_out_of` is `3`, `score_normalized_to_9` is **removed** (no honest normalisation of 3 non-representative proxies onto a 9-point scale exists), the label is `SNAPSHOT_PARTIAL_PIOTROSKI`, and the warning states the true breakdown — 3 scored here, F2 answered in `cash_flow_quality.cfo_to_ni_ratio`, and 5 genuinely deferred (F3, F6–F9). | The output invited "Piotroski 3/5" or "5.4/9" headlines that mean nothing. | **Now redundant defence-in-depth:** report the score as "snapshot proxy: 3 of 3 scored tests" and name the three. The envelope can no longer itself suggest a 9-point scale. |
| G2 | F4 is an absolute 5.0 BDT per share; F5 a level (`< 0.5`). | Scale-dependent and level-based; not the Piotroski tests. | Describe them by what they are (§3.1), not by the F-Score names. |
| G3 | X4 thresholds 1.81 and 2.89 resemble composite Altman Z-score zone boundaries, applied here to a single unweighted ratio; their provenance is not documented. `debt_to_equity` is applied to banks, NBFIs and insurers, whose balance sheets are structurally leveraged. | False distress on financials; no real Altman Z. | For a bank, NBFI or insurer (from Tier-1 context), state that F5 and X4 are not meaningful. Always write "Altman X4 proxy", never "Z-score". |
| G4 | `nocfps: null` becomes 0.0 and returns `EARNINGS_NO_CASH` plus `PIOTROSKI_WEAK`, so `FUNDAMENTAL_DISTRESS_RISK` (verified). Other nulls likewise become 0.0. | Missing data is reported as a forensic finding. | Check the bundle for null/absent-by-coercion values before narrating a distress result. |
| G5 | Negative EPS with positive `nocfps` gives `LOSS_MAKER_WITH_CASH`, no red flag, `FUNDAMENTAL_BACKED` (verified: `eps -3.0`, `nocfps 18.4`). `pe` is not reconciled with `eps`. | A reported loss can be "backed". | If EPS <= 0, say "loss-making" first, and do not call the company profitable. Flag any `pe`/`eps` inconsistency. |
| G6 | `CFO_TO_NI_BELOW_PARITY` (verified at 0.74) and `EPS_AND_PE_UNAVAILABLE` do not affect the disposition. | Weak or untested cash conversion still reads `BACKED`. | Say "backed by the tests that could run", and name the unresolved one. |
| G7 | Valuation notes never affect the disposition. | A P/E of 48 still returns `BACKED`. | Report the valuation note separately; do not fold it into a quality claim. |
| G8 | `DATA_QUALITY_FLAG` (combined stake > 100) appears only inside `sponsor_audit.flags`. `as_of_date` is echoed, not validated (fixtures dated 2026-09-25 are a Friday). | Silent data problems. | Scan every nested `flags` array, not just `red_flags`. State the data date. |

---

## 4. Reasoning Rubric (AI layer, post-script)

1. **Validate transport** (exit 0, JSON parses, `status == "OK"`). Otherwise blocked; report `reasons`.
2. **Run the G4 to G6 checks** on the bundle before trusting the disposition.
3. **Map the disposition.**
   - `FUNDAMENTAL_BACKED`: eligible to proceed to Skill 4. Word it "backed by the tests that could run" and list unresolved ones.
   - `FUNDAMENTAL_NEUTRAL`: proceed with the single weak signal named (`PIOTROSKI_WEAK` or `SPONSOR_WEAK`) and the size decision left to Skill 4.
   - `FUNDAMENTAL_DISTRESS_RISK`: do not publish BUY. Downgrade to OBSERVE or AVOID and name every red flag. For a held name, hand the disclosure to Skill 5.
4. **Cite numbers verbatim from the envelope.** Never recompute a ratio.
5. **List `deferred_components` by id,** plus what full Altman would need: working capital, retained earnings, EBIT, total assets, none of which are in the bundle.
6. **Apply the financials caveat** (G3) when the issuer is a bank, NBFI or insurer.
7. **State scope.**

---

## 5. High-Trust Output Protocol

- **Known facts:** every numeric field in the envelope and the bundle.
- **Working assumptions (label them):** `nocfps` and `eps` are for the same reporting period; `director_pct` and `institute_pct` reflect the latest published shareholding pattern; `debt_to_equity` is liabilities-to-equity.
- **Invalidates the result:** a new results release, a restatement, an auditor qualification, a change in shareholding, a category change.
- **Missing information (state it):** the reporting period and audit status of `eps` and `nocfps`, the shareholding as-of date, the sector, and every deferred component.

---

## 6. DSE Market Microstructure & Reporting Context

Dated 2026-09-28; verify against current DSE/BSEC notices before quoting.

- **Audited vs. unaudited.** DSE issuers publish audited annual accounts and unaudited quarterly statements. A P/E or EPS built on unaudited interim figures, or on trailing quarters, can differ materially from the audited annual basis the margin regulator has discussed. The bundle does not say which it is.
- **Profit without cash.** Reported EPS beside negative operating cash flow per share is the pattern `EARNINGS_NO_CASH` exists to catch. It is a known reporting-quality warning in thinly audited markets, and it is why a "reasonable" P/E is not evidence of quality.
- **Category Z is a reporting-failure classification.** Z covers issuers that miss the AGM, declare no annual dividend, stay out of operation for more than six months, or carry accumulated losses above paid-up capital (per DSE/BSEC listing rules; amended in 2020; verify current text). A forensic distress result on an A or B name is an early-warning sign of the same failures. Z shares settle T+3 and lose margin eligibility; in one 22-share re-labelling batch, every share fell on the first session and more than half fell over 9% (Financial Express).
- **Sponsor floor.** BSEC guidance expects sponsors and directors to hold a minimum aggregate stake (30% as encoded in the script). Falling below it, or a thin institutional presence, means less structural support in a sell-off and thin buy-side depth at a lower circuit.
- **Margin link.** Under the BSEC (Margin) Rules, 2025 as amended in August 2026, eligible names (A and B, P/E up to 40, per press reports; see Skill 1 §6.3) can be liquidated on notice below 50% equity and without notice below 25%. A distress result on a name someone intends to fund with margin is a direct forced-liquidation risk, not a style point.
- **No shorting.** `AGENTS.md` records short selling as illegal on DSE. A distress finding can only lead to "avoid" or reducing a settled holding.

---

## 7. Institutional Narrative Exemplar

Real fixture: `skill3_earnings_no_cash.json`. Every number is from the bundle or envelope.

**Before (naive LLM summary; do not emit):**

> EARN_NO_CASH looks like a decent earner: EPS of 4.00, a P/E of 18 in the fair-value band and a reasonable 2.5x book. Debt-to-equity of 0.8 is manageable, and the low Piotroski score is just a snapshot artefact. Fundamentals are fine for a BUY.

Defects: (1) buries `FUNDAMENTAL_DISTRESS_RISK`; (2) uses valuation bands as quality evidence; (3) drops NOCFPS of −2.50; (4) waves away the proxy score instead of naming what it tests; (5) contradicts `ALTMAN_DISTRESS_PROXY` with "manageable"; (6) never mentions sponsors, deferred tests or scope.

**After (institutional fund-risk synthesis):**

> **FORENSIC SCREEN: EARN_NO_CASH · FUNDAMENTAL_DISTRESS_RISK. No BUY on fundamentals.**
>
> **Core finding:** reported EPS is 4.00 but net operating cash flow per share is −2.50 (`EARNINGS_NO_CASH`, `NEGATIVE_CFO`). The earnings are not converting to cash.
>
> **Four red flags:** `PIOTROSKI_WEAK` (snapshot proxy score 0 of the 3 tests scored); `ALTMAN_DISTRESS_PROXY` (X4 proxy 1.25, below the script's 1.81 threshold; this is a single-component proxy, not an Altman score); `CASH_FLOW_RED_FLAG`; `SPONSOR_WEAK` (directors 22.0%, institutions 8.0%, combined 30.0% against a 40.0% floor; the director stake is under the 30% guidance).
>
> **What passed, and why it does not rescue the name:** P/E 18.0 and P/NAV 2.5 sit in normal valuation bands, but they are multiples of earnings the cash flow does not support. Valuation does not enter the disposition.
>
> **Boundaries:** nothing here supports leverage. If margin financing were used (eligibility unconfirmed; see Skill 1), a price fall would meet the notice and forced-liquidation thresholds with thin sponsor and institutional support behind the stock.
>
> **Not verified or deferred:** `F2_CFO_gt_NI` (covered by the cash-flow audit), `F3_ROA_change_YoY`, `F6_current_ratio_change`, `F7_no_dilution`, `F8_gross_margin_trend`, `F9_asset_turnover_trend`; the components a full Altman score needs (working capital, retained earnings, EBIT, total assets); whether EPS and cash flow are audited annual or unaudited interim figures; the shareholding as-of date; the sector (leverage proxies do not apply to banks or insurers). Bundle date 2026-09-25 is a Friday, a DSE closed day.
>
> **Scope:** snapshot proxies only. This is not a Piotroski F-Score or an Altman Z-score, and it gives no view on price or timing.

---

## 8. Test Vectors (real fixtures, verified outputs)

```bash
python3 .agents/skills/dse-forensic-accounting/scripts/piotroski_altman.py --input .agents/skills/fixtures/skill3_full_strength.json
python3 -m pytest tests/skills/test_skills.py -q -k Skill3
```

| Fixture | Ticker | Proxy score | X4 / verdict | Cash-flow | Red flags | Disposition |
|---------|--------|-------------|--------------|-----------|-----------|-------------|
| `skill3_full_strength.json` | SQURPHARMA | 3 | 8.33 / `LIKELY_SOLVENT` | ratio 1.16, `CFO_QUALITY_HIGH` | none | `FUNDAMENTAL_BACKED` |
| `skill3_earnings_no_cash.json` | EARN_NO_CASH | 0 | 1.25 / `POSSIBLE_DISTRESS_SIGNAL` | `EARNINGS_NO_CASH`, `NEGATIVE_CFO` | `PIOTROSKI_WEAK`, `ALTMAN_DISTRESS_PROXY`, `CASH_FLOW_RED_FLAG`, `SPONSOR_WEAK` | `FUNDAMENTAL_DISTRESS_RISK` |
| `skill3_eps_impute.json` | NO_EPS | 3 | 2.5 / `GREY_ZONE` | `eps_source: imputed_from_close_over_pe`, EPS 5.71, ratio 1.22 | none | `FUNDAMENTAL_BACKED` |

Probe vectors (modify `skill3_full_strength.json`): `nocfps: null` gives `EARNINGS_NO_CASH` and `FUNDAMENTAL_DISTRESS_RISK`; `debt_to_equity -0.5` gives `POSSIBLE_DISTRESS_SIGNAL` with `x4_book_to_liabilities: null`; `debt_to_equity 0` gives `"infinite"`, `LIKELY_SOLVENT`; `debt_to_equity 1.2` gives X4 0.83 and a lone `ALTMAN_DISTRESS_PROXY`, so `FUNDAMENTAL_DISTRESS_RISK`; `eps -3.0` gives `LOSS_MAKER_WITH_CASH` and `FUNDAMENTAL_BACKED`; `eps 25.0` gives ratio 0.74, `CFO_TO_NI_BELOW_PARITY`, still `BACKED`; `eps 100.0` gives ratio 0.18, `CFO_TO_NI_DIVERGENCE`, `FUNDAMENTAL_DISTRESS_RISK`; `eps` removed with `pe -4.0` gives `EPS_AND_PE_UNAVAILABLE`, `BACKED`; `director_pct 70, institute_pct 50` clamps to 100 with `DATA_QUALITY_FLAG`; `pe 48.0` gives `GROWTHY_EXPENSIVE` and stays `BACKED`. A weak-sponsor vector (`director_pct 18`, `institute_pct 12`, `nocfps 8`, `eps 4.5`, `pe 12`, `debt_to_equity 0.30`) returns `FUNDAMENTAL_NEUTRAL` with `SPONSOR_WEAK` and proxy score 3.

---

## 9. Authority & Signature

- **Owner:** DSE Trading Assistant / Quant + Risk Desks
- **Engine version:** Tier-1 rules engine v2.1
- **Failure policy:** Default-closed at the orchestrator. The script coerces bad numerics rather than rejecting them; the compensating controls in §3.3 carry that risk.
