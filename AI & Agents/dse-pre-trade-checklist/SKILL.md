---
name: dse-pre-trade-checklist
description: Mandatory pre-publication compliance gate for the DSE Trading Assistant. Deterministically enforces Category Z exclusion (platform policy), the no-short rule, the unsettled-holding exit block (SELL/TRIM), the upper-circuit chase trap (BUY at >= 98.5% of circuit_up), an illiquidity rejection, and a P/E-based margin-eligibility warning. Emits a PASS/REJECT envelope that the AI layer may narrate and tighten but never loosen.
version: "1.1.0"
tags: ["dse", "trading", "compliance", "pre-trade", "bsec", "settlement", "circuit-breaker", "margin"]
---

# DSE Pre-Trade Checklist (Skill 1 of 6)

> **Governing principle:** No verdict (BUY, SELL, TRIM, EXIT, AVOID, OBSERVE) leaves Tier-2 unless this gate has run and its envelope has been honoured. The script does the math. The AI layer classifies, explains, and may tighten a result. It never loosens one.

**Document status.** v1.1.1, 2026-09-29. Every field, code and boundary below was verified by executing `scripts/pre_trade_gate.py` (8/8 Skill-1 fixtures pass). v1.1.1 reflects plan 0020 Phase 3, which parses `is_settled` strictly and fails closed to unsettled (G2). No check, threshold or verdict override is otherwise affected. Regulatory statements in §6 are dated and sourced; treat them as perishable.

---

## 0. Runtime invariants (read before anything else)

1. **A crash is not a rejection unless the caller makes it one.** The script catches only `ValueError` and `JSONDecodeError`. A `null` in `close`, `circuit_up`, `pe`, `trades`, `volume` or `holding_quantity` raises `TypeError`: exit code 1, traceback on stderr, **empty stdout**. The orchestrator MUST treat any non-zero exit code, empty stdout, or unparseable stdout as `REJECT` (`GATE_CRASH`) and publish nothing.
2. **`is_settled` is parsed strictly, and fails closed.** It must be a JSON boolean; a string is accepted only if it spells one (`true`/`1`/`yes`, or `false`/`0`/`no`/empty), and anything else is treated as **unsettled** rather than by Python truthiness. `bool("false")` is `True`, and a settlement gate that can be opened by a stringified `false` is no gate at all (§3.3, G2). Numeric fields must be numbers, never `null`.
3. **Compliance only.** A `PASS` says nothing about signal quality, fundamentals, sizing, or margin eligibility beyond the P/E screen. Skills 2 to 4 own those questions.
4. **Tighten, never loosen.** The AI layer may downgrade a `PASS` where §3.3 lists a compensating control. It may not convert a `REJECT` into anything else, override a `verdict_override`, or invent a field.

---

## 1. Capabilities & Triggers

**Invoke (mandatory, never optional):**

- Whenever Tier-1 produces a verdict that Tier-2 intends to publish or push (Telegram, webhook, email, mobile).
- At the start of any batch screen ("run the screener on the top 20 by volume").
- As the first hop in `AIVerdictPayload` assembly.

**Trigger phrases:** "Send me the verdict on SQURPHARMA", "What should I do with BEXIMCO today?", "Run the screener on top gainers", "Alert me when X is a BUY".

If any field in §2 marked *required* is absent, the script returns `REJECT` with `MISSING_FIELDS:<list>`. The AI layer must not impute compliance fields; the bundling pipeline must be repaired.

---

## 2. Input Contract

```json
{
  "ticker": "ACMELAB",
  "as_of_date": "2026-09-25",
  "verdict": "BUY",
  "holding_quantity": 0,
  "is_settled": false,
  "category": "A",
  "close": 85.0,
  "circuit_up": 92.4,
  "circuit_down": 75.6,
  "pe": 45.3,
  "trades": 700,
  "volume": 50000
}
```

| Field | Type | Required | Handling in the script |
|-------|------|----------|------------------------|
| `ticker` | string | yes | Echoed to `meta`. |
| `as_of_date` | string `YYYY-MM-DD` | yes | **Shape check only** (length 10, dashes at index 4 and 7). Not validated as a real date, session day or freshness. |
| `verdict` | string | yes | `.upper().strip()`. Unrecognised values (HOLD, OBSERVE, AVOID, WATCH) pass Checks 2 to 4 untouched. |
| `holding_quantity` | integer | yes | `int()`; floats truncate. |
| `is_settled` | **JSON boolean** | yes (presence) | `_strict_bool()`. A string is read only if it spells a boolean; anything unrecognised falls closed to **unsettled** (G2). |
| `category` | string | yes | `.upper().strip()`. Only the literal `Z` is acted on. |
| `close` | number | yes | `float()`. |
| `circuit_up` | number | yes (presence) | `float()`. A value `<= 0` silently disables Check 4. |
| `pe` | number | yes | `float()`. Negative, zero and NaN pass Check 5 without a warning. |
| `trades` | integer | yes | `int()`. |
| `volume` | integer | yes | `int()`. |

**Accepted and ignored:** `circuit_down`, `sector`, `composite_score`, and any other key. (The v1.0 text listed `circuit_down` and `sector` as "consumed". They are not.)

---

## 3. Deterministic Pre-Execution

```bash
# from the repo root
python3 .agents/skills/dse-pre-trade-checklist/scripts/pre_trade_gate.py --input bundle.json
cat bundle.json | python3 .agents/skills/dse-pre-trade-checklist/scripts/pre_trade_gate.py
```

(Use `python` where `python3` is not on PATH; `.agents/skills/run_all.sh` auto-detects.) Stdlib only: `argparse`, `json`, `sys`.

### 3.1 The six checks, exactly as implemented

| # | Check | Condition | Applies to verdict | Outcome | Code |
|---|-------|-----------|--------------------|---------|------|
| 1 | Category Z exclusion | `category == "Z"` | **all** | `REJECT`, no override | reason `CATEGORY_Z_EXCLUDED` |
| 2 | No-short rule | `verdict ∈ {SELL, TRIM, EXIT}` ∧ `holding_quantity <= 0` | SELL, TRIM, EXIT | `REJECT`, `verdict_override = "AVOID"` | reason `NO_SHORT_RULE` |
| 3 | Unsettled exit | `verdict ∈ {SELL, TRIM}` ∧ `holding_quantity > 0` ∧ `is_settled` falsy | SELL, TRIM **only** | `REJECT`, `verdict_override = "HOLD_UNSETTLED"` (wins over `AVOID`) | reason `HOLD_UNSETTLED` |
| 4 | Upper-circuit chase trap | `verdict == "BUY"` ∧ `circuit_up > 0` ∧ `close >= circuit_up × 0.985` (inclusive) | BUY | `REJECT`, no override | reason `UPPER_CIRCUIT_CHASE` |
| 5 | Margin screen | `pe > 40.0` (strict; `pe == 40.0` passes) | **all** | **Warning only**, status unaffected | warning `MARGIN_INELIGIBLE` |
| 6 | Illiquidity | `trades < 50` ∨ `volume < 5000` (strict; 50 and 5,000 pass) | **all** | `REJECT`, no override | reason `ILLIQUID_EXECUTION` |
| adv. | Date-shape advisory | `as_of_date` not `YYYY-MM-DD`-shaped | all | Warning only | warning `OFF_HOURS_ACK` |
| pre | Required fields | any name in §2 missing | all | `REJECT`, no override | reason `MISSING_FIELDS:<a,b,c>` |
| pre | Parse failure | invalid JSON, empty stdin, or non-numeric string in a numeric field | all | `REJECT`, no override | reason `PARSE_ERROR: <message>` |

`status = "PASS"` if and only if `reasons` is empty. Warnings never change `status`. Several reasons can co-exist (a Z-category BUY on an illiquid book returns both).

### 3.2 Gate envelope

Real output for `fixtures/skill1_margin_flag.json`:

```json
{
  "status": "PASS",
  "verdict_override": null,
  "reasons": [],
  "warnings": [
    "MARGIN_INELIGIBLE: PE=45.30 exceeds BSEC 2025 threshold (40.0). Cash account mandatory; margin account prohibited."
  ],
  "meta": {
    "ticker": "ACMELAB",
    "as_of_date": "2026-09-25",
    "original_verdict": "BUY",
    "verdict_override": null,
    "status": "PASS",
    "checks_executed": ["CATEGORY_Z", "NO_SHORT_RULE", "HOLD_UNSETTLED", "CHASE_TRAP", "MARGIN_PE", "ILLIQUID_EXECUTION", "OFF_HOURS"]
  }
}
```

| Key | Type | Values |
|-----|------|--------|
| `status` | string | `PASS`, `REJECT` |
| `verdict_override` | string or null | `null`, `AVOID`, `HOLD_UNSETTLED` |
| `reasons` | string[] | Each starts with a code: `MISSING_FIELDS`, `PARSE_ERROR`, `CATEGORY_Z_EXCLUDED`, `NO_SHORT_RULE`, `HOLD_UNSETTLED`, `UPPER_CIRCUIT_CHASE`, `ILLIQUID_EXECUTION` |
| `warnings` | string[] | `MARGIN_INELIGIBLE`, `OFF_HOURS_ACK` |
| `meta` | object | `ticker`, `as_of_date`, `original_verdict` (upper-cased), `verdict_override`, `status`, `checks_executed` (static list). On `PARSE_ERROR` the whole `meta` is `{"error_class": "<ExceptionName>"}`. |

`HOLD_UNSETTLED` is both a reason code and an override value. `checks_executed` is a fixed list emitted even when the run aborted on `MISSING_FIELDS`; do not cite it as proof that checks ran (G9).

### 3.3 Gap register: verified behaviours that are *not* protections

Each row was reproduced by execution on 2026-09-28. "Compensating control" is what the orchestrator or AI layer must do. A row marked **Closed by plan 0020** was a live defect in the script itself, fixed at the source; its compensating control is retained as redundant defence-in-depth rather than as the only defence. The remaining rows are script behaviours that are still open.

| ID | Verified behaviour | Failure mode | Compensating control |
|----|--------------------|--------------|----------------------|
| G1 | `null` in a numeric field raises uncaught `TypeError` (exit 1, no stdout). `"abc"` in `trades` is caught and returns `PARSE_ERROR`. | No envelope on bad data; "default-closed" depends on the caller. | Non-zero exit or unparseable stdout ⇒ `REJECT` (`GATE_CRASH`). See §0.1. |
| G2 | **Closed by plan 0020 (Phase 3, 2026-09-29).** *Previously:* `is_settled: "false"` (string) on an unsettled TRIM returned `PASS`, because `bool("false")` is `True` in Python. *Now:* `is_settled` is parsed by a strict boolean parser that accepts only a real JSON boolean or a string that spells one (`true`/`1`/`yes` → settled; `false`/`0`/`no`/empty → unsettled) and falls back to **unsettled** for anything else. The gate is fail-closed because `is_settled` gates a sell: the safe failure mode for an ambiguous settlement signal is to block the sell, not permit it. | *(historical)* A string-typed feed silently switched the settlement gate off and authorised a sell BSEC's T+2/T+3 rule forbids. | **Now redundant defence-in-depth:** the gate rejects an unsettled TRIM regardless of how `is_settled` was typed. A bundle builder that stringifies booleans is still a data-pipeline defect worth surfacing, but it can no longer open the gate. |
| G3 | `EXIT` on an unsettled holding returns `PASS` (Check 3 covers SELL and TRIM only). | An exit verdict on shares that cannot yet be sold clears the gate. | Treat EXIT with `is_settled != true` as `HOLD_UNSETTLED` (tighten only). Recommended patch: add EXIT to Check 3. |
| G4 | Only `Z` is rejected. `category: "X"`, `"G"` and `""` return `PASS`. The v1.0 claim "anything not A/B/N is treated as Z" is not implemented. | Unknown or greenfield categories pass clean. | Category outside `{A, B, N}` ⇒ do not publish BUY; disclose "category not recognised by gate policy; manual review". |
| G5 | Margin screen tests P/E only. `category: "N"` with `pe: 45` warns; `category: "N"` with `pe: 12` does not; `pe <= 0` never warns. | False negatives on margin eligibility (see §6.3: N, G, Z, SME, ATB, OTC are excluded regardless of P/E). | Prefer the DSE marginable-securities list when Tier-1 supplies it. Never state "margin-eligible" from a clean gate. |
| G6 | No session-calendar logic. `as_of_date: "2026-09-26"` (a Saturday) passes silently. The fixtures' `2026-09-25` is a Friday, a DSE weekend day. `OFF_HOURS_ACK` fires on malformed date strings only. | Stale or weekend bundles clear the gate. | AI layer states the bundle date and weekday and refuses to call it "live" unless Tier-1 attests freshness. |
| G7 | `circuit_up <= 0` skips Check 4 without a warning. `circuit_down` is never read. | A missing band removes the chase-trap protection. | Treat `circuit_up <= 0` as an invalid bundle: block BUY. |
| G8 | Checks 1 and 6 apply to every verdict, including HOLD, AVOID and OBSERVE, and neither sets an override. | A held name that is re-labelled Z or turns illiquid gets *no* guidance, at the moment the holder most needs it. | Orchestrator emits a "held-position exception" (manual review; no buy/sell verdict) instead of silence. |
| G9 | `meta.checks_executed` is static, present even after `MISSING_FIELDS`. | Audit trail overstates the checks run. | Cite `reasons`, not `checks_executed`, in any audit text. |
| G10 | Message text drifts from the rule. (a) `CATEGORY_Z_EXCLUDED` says "BSEC prohibits buy"; Z shares remain tradable for cash. (b) `MARGIN_INELIGIBLE` says "margin account prohibited"; the *security* is ineligible for margin financing. (c) `ILLIQUID_EXECUTION` always prints both thresholds. | Regulatory misstatement if the text is copied. | Quote reason **codes** verbatim. Paraphrase the legal rationale per §6. Identify the violated liquidity clause from raw `trades` and `volume`. |

---

## 4. Reasoning Rubric (AI layer, post-gate)

1. **Validate transport first.** Exit code 0, JSON parses, `status` present. Otherwise `REJECT` (`GATE_CRASH`) and stop.
2. **Read `status`, `reasons`, `warnings`, `verdict_override` verbatim.** Never alter `status`.
3. **Apply overrides.**
   - `AVOID`: the upstream SELL/TRIM/EXIT becomes **AVOID**; `key_risks` gains the no-short entry.
   - `HOLD_UNSETTLED`: the upstream verdict becomes **HOLD_UNSETTLED**; state the settlement rule for the bundle `category` (T+2 for A/B/N, T+3 for Z) and do not invent a settlement date.
4. **Forward every warning.** `MARGIN_INELIGIBLE` must appear in `caveats`, worded as "not eligible for margin financing; fund from cash". Never drop it, never soften it.
5. **REJECT with no override** (Z, chase trap, illiquid, missing fields, parse error): publish no verdict. Show a "Trade blocked by pre-trade gate" notice with the reason **codes** and the raw values that tripped them.
6. **Run the §3.3 compensating controls** (G2, G3, G4, G7) before calling any `PASS` clean.
7. **Embed the envelope** unaltered as `pre_trade_gate` in the payload.
8. **State scope.** Every `PASS` narrative says what was and was not checked (§7 shows the shape).

---

## 5. High-Trust Output Protocol

### 5.1 Known facts (from the bundle and envelope)

`category`, `holding_quantity`, `is_settled`, `close`, `circuit_up`, `pe`, `trades`, `volume`, `as_of_date`, and everything in the envelope.

### 5.2 Working assumptions (label them)

- `circuit_up` is the live exchange band for the session. DSE defines the circuit breaker as the maximum percentage deviation of an order price from the instrument's base price; orders outside it are rejected. If the exchange re-anchors or changes a band intraday, the gate must be re-run.
- `holding_quantity` and `is_settled` come from the broker/portfolio snapshot at `as_of_date`, not from live custody.
- `pe` has an unstated basis (audited annual vs. trailing-including-unaudited-quarters). The margin regulator's basis governs eligibility (§6.3).

### 5.3 What invalidates a gate result

- Any portfolio change between snapshot and publication (a fill, a settlement).
- A new bundle with a different `close`, band, category or liquidity.
- A category change (re-labelling to Z), a change in the marginable list, or a rule amendment.

### 5.4 Missing information (state it plainly)

Court or regulator holds on the security, broker-specific house margin requirements above the regulatory floor, block-trade price bands (verify against the current DSE notice; the v1.0 "±5%" figure is unverified and has been removed), and whether the day is a public holiday.

---

## 6. DSE Market Microstructure & Regulatory Context

Dated. Verify against the current DSE/BSEC notice before quoting any figure to a user. The project itself flags trading hours and margin mechanics as historically unstable (see `AGENTS.md`).

### 6.1 Price-limit mechanics: why entering at the upper band is a trap

DSE enforces a circuit breaker as a band around a base price (in practice the prior close, per BSEC's 2022 order). Bands have been changed by regulator directive before, for example a temporary downward-only limit of 2.0% in March 2022 with the upper limit unchanged. So never hard-code a band percentage; read `circuit_up` from the bundle.

Two very different frozen states exist:

- **Buyer-exhaustion (upper-band lock).** Bids queue at the ceiling and offers are thin or absent. A late BUY fills only by queue priority, if at all. The remaining upside in the session is capped at `circuit_up − close`, while the next session re-bases the band on the new close. If the bid queue empties, the book gaps and there is no depth to absorb a seller.
- **Seller-lockout (lower-band lock).** Offers queue at the floor with no bids. A holder cannot exit at any price inside the band. Settlement (`is_settled == true`) is necessary for an exit but not sufficient: a locked-down stock is unsellable. Skill 5 carries this for held positions.

The 0.985 ratio in Check 4 is a fraction of the live band ceiling, not a percentage of price. Entering within 1.5% of the ceiling buys a sliver of upside against a gap-down tail, in an order book that exists only while the queue holds.

### 6.2 Settlement calendar and weekend gap exposure

- DSE trades **Sunday to Thursday**; Friday and Saturday are closed.
- Categories A, B and N settle **T+2** (DSE moved to T+2 in April 2014). **Z settles T+3**, after BSEC cut it from T+9 in 2020.
- Settlement counts trading days. A Thursday purchase of an A/B/N share reaches T+1 on Sunday and T+2 on Monday. It is unsellable across the entire Friday/Saturday closure, and a Z share is unsellable until Tuesday. Public holidays (including the multi-day Eid closures) push these dates out further, and the script has no holiday calendar.
- **No naked shorting.** `AGENTS.md` records short selling as illegal on DSE; Check 2 is the enforcement point. Any bearish view can only be expressed as reducing a settled holding or staying out.
- An unsettled position cannot be stopped out. A stop-loss is a plan, not a guarantee, for the first two sessions after a fill.

### 6.3 Margin regime: BSEC (Margin) Rules, 2025, as amended August 2026

The original rules were gazetted on 6 November 2025 (equity maintenance 75% of financing; forced sale at 50%), were challenged in the High Court on constitutionality, and were amended after a July 2026 draft and public consultation. The amended rules took effect on gazette publication in mid-August 2026 (BSEC statement of 18 August 2026). As reported by the press and to be confirmed against the gazette text:

- **Eligible securities:** category **A and B** with **P/E up to 40** (the P/E test is the valuation criterion for banks, non-life insurers and other sectors; life insurance is treated separately). **Z, N and G** categories and the **SME, ATB and OTC** boards are excluded.
- **Leverage:** margin loan ratio reported as 1:1 (equity to financing).
- **Call and forced-sale thresholds (eased):** prior notice when equity falls below 50% of financing; liquidation without prior notice if equity subsequently falls below 25%.
- DSE published a fresh marginable list (138 securities, 8 of them B-category) after the gazette.

Consequences for this gate: the P/E > 40 warning is a **necessary-condition proxy**, not the eligibility test. Membership of the DSE marginable list is authoritative (`dse_client.py` exposes the `/marginable-securities` endpoint). The regulator's P/E basis has been debated (latest audited annual EPS vs. trailing twelve months), so a bundle `pe` of 39 to 41 should be read as *unresolved* rather than eligible/ineligible.

### 6.4 Category framework and reporting irregularities

- **N** = newly listed (until first dividend and compliance), **G** = greenfield (listed before commercial operation), **Z** = issuers that miss the AGM, declare no annual dividend, stay out of operation for more than six months, or carry accumulated losses above paid-up capital (criteria per DSE/BSEC listing rules; amended in 2020; verify the current text).
- Z status is the exchange's own distress classification. In one re-labelling batch of 22 shares, every one fell on the first session and more than half fell over 9% (Financial Express). Z shares also lose margin eligibility and move to T+3.
- Z exclusion in this project is **platform policy** (`AGENTS.md`: excluded from buy candidates by default). The exchange still permits cash trading of Z shares. Do not tell a user that BSEC "prohibits" buying them.
- Issuer reporting is a mix of audited annual and unaudited quarterly figures, and reported EPS can sit alongside negative operating cash flow per share. That is Skill 3's territory, but it is why a clean P/E is not evidence of quality.

---

## 7. Institutional Narrative Exemplar

Inputs are the real fixtures. Every number below appears in the bundle or the envelope; nothing is estimated. (AIVerdictPayload field names such as `caveats`, `key_risks` and `pre_trade_gate` are inherited from v1.0 and were not re-verified against `ai_verdict.py` in this revision.)

### 7.1 `skill1_margin_flag.json`: PASS with a warning that is easy to lose

**Before (naive LLM summary; do not emit):**

> ✅ ACMELAB cleared the pre-trade compliance checks. Category A with healthy liquidity (700 trades), and a P/E of 45.3 is fair for a growth name. Enter near 85.00 and aim for the 92.40 upper circuit. Settlement is quick, so you can exit whenever you like.

Defects: (1) rounds "PASS with warning" up to "cleared" and drops `MARGIN_INELIGIBLE`; (2) calls a P/E the gate says exceeds 40 "fair"; (3) presents `circuit_up` (92.40) as a price target; (4) "exit whenever" contradicts T+2 settlement for category A; (5) implies the gate assessed fundamentals or value.

**After (institutional fund-risk synthesis):**

> **PRE-TRADE GATE: ACMELAB · BUY · bundle date 2026-09-25**
> **Status: PASS, one non-blocking warning.** This is a compliance screen only. It does not test signal quality, fundamentals or sizing; those checks have not run.
>
> **What the gate found:** no hard rejects. Category A; close 85.00 against `circuit_up` 92.40, so the chase trap did not fire; 700 trades and 50,000 shares, above the 50-trade and 5,000-share floors; a long entry on a flat book.
>
> **Warning `MARGIN_INELIGIBLE`:** P/E 45.30 is above the 40.0 screen. Treat this as a cash-only purchase: no margin financing.
>
> **Boundaries you should plan around:** category A settles T+2, so after a fill the shares cannot be sold, and no stop can execute on them, until settlement clears. 92.40 is the day's price ceiling, not a target.
>
> **Not verified:** whether ACMELAB is on the current DSE marginable list (the gate tests P/E only); which EPS basis the P/E uses; and freshness, since 2026-09-25 falls on a Friday, when DSE is closed. Confirm the bundle is from the last trading session before acting.

Why this is better: it reports the status without upgrading it; surfaces the warning in operational terms; cites only bundle and envelope values; separates band from target; and discloses three specific unknowns instead of a generic disclaimer.

### 7.2 `skill1_chase_trap.json`: REJECT with no override

**Before (naive):** "RENATA is pinned near its ceiling at 1395.00, which is very strong momentum. The circuit check raised a small flag, but a starter position seems reasonable. Just watch it."

**After (institutional):**

> **BLOCKED BY PRE-TRADE GATE: RENATA BUY not published.**
> Code `UPPER_CIRCUIT_CHASE`: close 1395.00 is within 1.5% of `circuit_up` 1408.00 (rule ceiling 1386.88). There is no downgrade override. This is a wait, not an AVOID.
> Why the rule exists: near the upper band the bid queue dominates and offers thin out, remaining upside is capped by the band, and if the queue clears the price can gap. A fill there would be unsellable for two sessions (category A, T+2).
> What would change the outcome: a fresh bundle whose close is below the ceiling. The gate is a statement about entry price and timing, not a judgement that RENATA is a poor company.

---

## 8. Test Vectors (real fixtures, verified outputs)

```bash
python3 .agents/skills/dse-pre-trade-checklist/scripts/pre_trade_gate.py --input .agents/skills/fixtures/skill1_clean_buy.json
python3 -m pytest tests/skills/test_skills.py -q          # 28 tests, all six skills
bash .agents/skills/run_all.sh                            # 27 inline vectors
```

| Fixture | Ticker / verdict | Expected envelope |
|---------|------------------|-------------------|
| `skill1_clean_buy.json` | SQURPHARMA BUY | `PASS`, no reasons, no warnings |
| `skill1_flat_sell.json` | BEXIMCO SELL, holding 0 | `REJECT`, `verdict_override: "AVOID"`, reason `NO_SHORT_RULE` |
| `skill1_unsettled_trim.json` | GP TRIM, holding 50, unsettled | `REJECT`, `verdict_override: "HOLD_UNSETTLED"`, reason `HOLD_UNSETTLED` |
| `skill1_unsettled_trim_string_bool.json` | as above but `is_settled: "false"` (string) | identical `REJECT` / `HOLD_UNSETTLED` — a stringified boolean cannot open the gate (G2) |
| `skill1_chase_trap.json` | RENATA BUY, close 1395.00, `circuit_up` 1408.00 | `REJECT`, no override, reason `UPPER_CIRCUIT_CHASE` (ceiling=1386.88) |
| `skill1_margin_flag.json` | ACMELAB BUY, P/E 45.3 | `PASS`, warning `MARGIN_INELIGIBLE` |
| `skill1_illiquid.json` | RANDOM BUY, trades 12, volume 800 | `REJECT`, no override, reason `ILLIQUID_EXECUTION` |
| `skill1_category_z.json` | ZSTOCK BUY, category Z | `REJECT`, no override, reason `CATEGORY_Z_EXCLUDED` |

Boundary vectors (not fixtures; reproduce with a modified `skill1_clean_buy.json`): `close` exactly `circuit_up × 0.985` rejects; `trades: 50, volume: 5000` passes; `trades: 49` rejects; `pe: 40.0` passes silently and `pe: 40.01` warns.

---

## 9. Authority & Signature

- **Owner:** DSE Trading Assistant / Compliance Desk
- **Engine version:** Tier-1 rules engine v2.1
- **Failure policy:** Default-closed at the orchestrator. The script fails closed on parse errors and missing fields, and on `is_settled` (G2); it fails *open* on the remaining gaps in §3.3, where the compensating controls exist to close them until the script is patched.
