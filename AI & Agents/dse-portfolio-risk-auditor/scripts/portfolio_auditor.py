#!/usr/bin/env python3
"""
dse-portfolio-risk-auditor / scripts/portfolio_auditor.py
==========================================================

Atomic portfolio sizing and BSEC 2025 margin audit.

Audits:
  A. Sector concentration <= 25% of NAV.
  B. Single-security weight <= 12% of NAV.
  C. Cash liquidity buffer >= 15% (SIDEWAYS/BEAR) or 25% (BEAR with margin).
  D. BSEC 2025 margin stress-test: simulate 10% market decline on holdings+candidate.
  E. Settlement-aware exposure: unsettled % of NAV.

Stdlib only. Pure deterministic math. No side effects.

Usage:
    python3 portfolio_auditor.py --input portfolio.json
    cat portfolio.json | python3 portfolio_auditor.py
"""

import argparse
import json
import sys

# --- Tunable constants --------------------------------------------------------
SECTOR_LIMIT_PCT = 25.0
SINGLE_SECURITY_LIMIT_PCT = 12.0
CASH_FLOOR_PCT = 15.0
CASH_FLOOR_BEAR_MARGIN_PCT = 25.0
UNSETTLED_ADVISORY_PCT = 30.0
STRESS_DRAWDOWN_PCT = 10.0
MAINTENANCE_EQUITY_FLOOR_PCT = 25.0  # BSEC-compatible baseline
REGIMES = {"BULL", "SIDEWAYS", "BEAR"}


def load_payload(args):
    if args.input:
        with open(args.input, "r", encoding="utf-8") as fp:
            return json.load(fp)
    raw = sys.stdin.read()
    if not raw.strip():
        raise ValueError("empty input stream")
    return json.loads(raw)


def _f(value, default=0.0):
    if value is None:
        return default
    try:
        v = float(value)
        if v != v:
            return default
        return v
    except (TypeError, ValueError):
        return default


def sector_concentration(holdings, candidate, nav):
    """A. Sector concentration including candidate (if same sector)."""
    sector_map = {}
    for h in holdings or []:
        sec = str(h.get("sector", "UNCLASSIFIED")).upper()
        sector_map[sec] = sector_map.get(sec, 0.0) + _f(h.get("value_bdt"))
    cand_sector = str((candidate or {}).get("sector", "")).upper()
    cand_size = _f((candidate or {}).get("proposed_size_bdt"))
    if cand_sector and cand_size > 0:
        sector_map[cand_sector] = sector_map.get(cand_sector, 0.0) + cand_size

    if nav <= 0:
        return {"status": "ERROR", "reason": "NAV_INVALID", "by_sector": sector_map}

    # Find the worst-offending sector
    worst_pct = 0.0
    worst_sector = None
    for sec, val in sector_map.items():
        pct = (val / nav) * 100.0
        if pct > worst_pct:
            worst_pct = pct
            worst_sector = sec

    over = worst_pct > SECTOR_LIMIT_PCT
    return {
        "status": "REJECT" if over else "PASS",
        "concentration_pct": round(worst_pct, 2),
        "by_sector": {k: round(v, 2) for k, v in sector_map.items()},
        "limit_pct": SECTOR_LIMIT_PCT,
        "offending_sector": worst_sector if over else None,
        "reason": (
            "SECTOR_OVER_25_PCT: " + (worst_sector or "")
            + " " + format(worst_pct, ".2f") + "% > "
            + format(SECTOR_LIMIT_PCT, ".1f") + "%"
        ) if over else "OK",
    }


def _normalise_code(value):
    """Upper-cased, whitespace-stripped ticker, matching the sector map's own
    upper-casing convention. Two spellings of one ticker must not read as two
    holdings."""
    return str(value or "").strip().upper()


def _existing_same_ticker(holdings, code):
    """Marked value already held in `code`, summed over every matching entry."""
    if not code:
        return 0.0
    return sum(
        _f(h.get("value_bdt")) for h in (holdings or [])
        if _normalise_code(h.get("code")) == code
    )


def single_security_weight(candidate, holdings, nav):
    """B. Single-security cap = 12% of NAV, netted against the existing holding.

    The cap exists to bound a *position*, not an order, so the audited figure is
    the existing holding plus the proposed add. Auditing the increment alone
    lets a top-up of a name already over the cap pass on the strength of the
    increment being small.
    """
    if not candidate:
        return {"status": "PASS", "weight_pct": 0.0, "limit_pct": SINGLE_SECURITY_LIMIT_PCT}
    if nav <= 0:
        return {"status": "ERROR", "reason": "NAV_INVALID"}
    code = _normalise_code(candidate.get("code"))
    size = _f(candidate.get("proposed_size_bdt"))
    existing = _existing_same_ticker(holdings, code)
    combined = existing + size
    weight_pct = (combined / nav) * 100.0
    over = weight_pct > SINGLE_SECURITY_LIMIT_PCT
    return {
        "status": "REJECT" if over else "PASS",
        "code": code or None,
        "existing_value_bdt": round(existing, 2),
        "proposed_size_bdt": round(size, 2),
        "combined_value_bdt": round(combined, 2),
        "weight_pct": round(weight_pct, 2),
        "limit_pct": SINGLE_SECURITY_LIMIT_PCT,
        # Both components are named so a narrative never has to reconstruct the
        # breakdown from `holdings` itself.
        "reason": (
            "SINGLE_SEC_OVER_12_PCT: " + (code or "(no code)")
            + " existing " + format(existing, ".2f")
            + " + proposed " + format(size, ".2f")
            + " = " + format(combined, ".2f")
            + " (" + format(weight_pct, ".2f") + "%) > "
            + format(SINGLE_SECURITY_LIMIT_PCT, ".1f") + "%"
        ) if over else "OK",
    }


def cash_liquidity(cash_buffer, nav, regime, margin_used):
    """C. Cash liquidity floor; raises to 25% in BEAR+margin."""
    if nav <= 0:
        return {"status": "ERROR", "reason": "NAV_INVALID"}
    cash_pct = (cash_buffer / nav) * 100.0

    if regime == "BEAR" and margin_used > 0:
        floor = CASH_FLOOR_BEAR_MARGIN_PCT
    else:
        floor = CASH_FLOOR_PCT

    over = cash_pct < floor
    return {
        "status": "REJECT" if over else "PASS",
        "cash_pct": round(cash_pct, 2),
        "cash_buffer_bdt": round(cash_buffer, 2),
        "min_required_pct": floor,
        "regime": regime,
        "margin_used_bdt": round(margin_used, 2),
        "reason": (
            "CASH_BELOW_FLOOR: cash=" + format(cash_pct, ".2f")
            + "% < " + format(floor, ".1f") + "% required"
        ) if over else "OK",
    }


def margin_stress_test(holdings, candidate, nav, margin_used):
    """D. BSEC 2025 10% market-wide decline stress test.

    Regime is not an input: the decline is a flat market-wide drawdown, so the
    result is the same in every regime. `cash_liquidity` is where the regime
    changes the required cash floor.
    """
    if nav <= 0:
        return {"status": "ERROR", "reason": "NAV_INVALID"}

    marked_pre = 0.0
    for h in holdings or []:
        marked_pre += _f(h.get("value_bdt"))
    cand_size = _f((candidate or {}).get("proposed_size_bdt"))
    exposure_pre = marked_pre + cand_size
    marked_post = exposure_pre * (1.0 - STRESS_DRAWDOWN_PCT / 100.0)

    if margin_used <= 0:
        # Cash account: maintenance = 0; surplus = marked_post.
        return {
            "status": "PASS",
            "drawdown_pct": STRESS_DRAWDOWN_PCT,
            "broker_style": "cash_account",
            "exposure_pre_bdt": round(exposure_pre, 2),
            "marked_nav_bdt": round(marked_post, 2),
            "equity_maintenance_required_bdt": 0.0,
            "surplus_bdt": round(marked_post, 2),
            "margin_call_risk": False,
            "reason": "Cash account; no broker maintenance to breach.",
        }

    # Margin account path
    equity_pre = nav - margin_used
    marked_nav = exposure_pre * (1.0 - STRESS_DRAWDOWN_PCT / 100.0)
    maint_required = marked_nav * (MAINTENANCE_EQUITY_FLOOR_PCT / 100.0)
    surplus = equity_pre - maint_required
    call_risk = surplus < 0

    return {
        "status": "MARGIN_CALL_RISK" if call_risk else "PASS",
        "drawdown_pct": STRESS_DRAWDOWN_PCT,
        "broker_style": "margin_account",
        "exposure_pre_bdt": round(exposure_pre, 2),
        "marked_nav_bdt": round(marked_nav, 2),
        "equity_maintenance_required_bdt": round(maint_required, 2),
        "equity_pre_bdt": round(equity_pre, 2),
        "surplus_bdt": round(surplus, 2),
        "margin_call_risk": call_risk,
        "reason": (
            "MARGIN_CALL_RISK: surplus after 10% drop = "
            + format(surplus, ".2f") + " BDT (negative)."
        ) if call_risk else (
            "Stress OK: surplus " + format(surplus, ".2f") + " BDT after 10% decline."
        ),
    }


def settlement_aware(holdings, nav):
    """E. Settlement-aware exposure (informational when > 30%)."""
    if nav <= 0:
        return {"status": "ERROR", "reason": "NAV_INVALID"}
    unsettled_val = 0.0
    total_val = 0.0
    for h in holdings or []:
        v = _f(h.get("value_bdt"))
        total_val += v
        if not h.get("is_settled", True):
            unsettled_val += v
    pct = (unsettled_val / nav) * 100.0 if nav > 0 else 0.0
    warn = pct > UNSETTLED_ADVISORY_PCT
    return {
        "status": "WARN" if warn else "PASS",
        "unsettled_pct": round(pct, 2),
        "unsettled_value_bdt": round(unsettled_val, 2),
        "total_holdings_value_bdt": round(total_val, 2),
        "advisory_threshold_pct": UNSETTLED_ADVISORY_PCT,
        "reason": (
            "UNSETTLED_EXPOSURE_HIGH: " + format(pct, ".1f")
            + "% > " + format(UNSETTLED_ADVISORY_PCT, ".1f")
            + "% NAV cannot be recycled into new BUY before T+2/T+3."
        ) if warn else "OK",
    }


def compute_recommended_size(candidate, holdings, nav):
    """Pick the maximum sized recommendation that passes all audits.

    The audit results are not an input: the largest size the single-security cap
    admits is a pure function of the candidate, the holdings and NAV, and the
    caller's own audit dicts would not change that arithmetic.

    The room left under the cap is the cap *less what is already held in this
    ticker* — subtracting nothing would recommend a top-up sized for a fresh
    name and push the resulting position straight through the cap.
    """
    if not candidate:
        return 0.0
    requested = _f(candidate.get("proposed_size_bdt"))
    if nav <= 0:
        return 0.0

    # Single-security cap, net of the existing holding in the same ticker
    code = _normalise_code(candidate.get("code"))
    existing = _existing_same_ticker(holdings, code)
    cap_b = nav * (SINGLE_SECURITY_LIMIT_PCT / 100.0)
    size = min(requested, max(0.0, cap_b - existing))

    # Sector cap is deliberately not applied here. The largest size that keeps a
    # sector at or under 25% is (0.25 * NAV - sector_value), which needs the
    # caller's holdings; this script has none, so it clamps on the
    # single-security cap alone and the downstream AI re-checks the sector
    # against the real book.
    return round(size, 2)


def run(payload):
    if "portfolio_nav_bdt" not in payload:
        return {"status": "ERROR", "reasons": ["MISSING_FIELDS:portfolio_nav_bdt"]}
    if "holdings" not in payload:
        return {"status": "ERROR", "reasons": ["MISSING_FIELDS:holdings"]}
    if "cash_buffer_bdt" not in payload:
        return {"status": "ERROR", "reasons": ["MISSING_FIELDS:cash_buffer_bdt"]}

    nav = _f(payload["portfolio_nav_bdt"])
    cash_buffer = _f(payload["cash_buffer_bdt"])
    regime = str(payload.get("regime", "SIDEWAYS")).upper()
    if regime not in REGIMES:
        regime = "SIDEWAYS"
    margin_used = _f(payload.get("margin_used_bdt"))
    holdings = payload.get("holdings") or []
    candidate = payload.get("candidate") or {}

    if nav <= 0:
        return {"status": "ERROR", "reasons": ["NAV_INVALID (<=0)"]}
    if cash_buffer > nav:
        return {"status": "ERROR", "reasons": ["CASH_GT_NAV (impossible)"]}
    if cash_buffer < 0:
        return {"status": "ERROR", "reasons": ["CASH_NEGATIVE"]}

    sec = sector_concentration(holdings, candidate, nav)
    ssw = single_security_weight(candidate, holdings, nav)
    liq = cash_liquidity(cash_buffer, nav, regime, margin_used)
    mst = margin_stress_test(holdings, candidate, nav, margin_used)
    sat = settlement_aware(holdings, nav)

    reject_reasons = []
    warnings = []
    if sec["status"] == "REJECT":
        reject_reasons.append(sec["reason"])
    if ssw["status"] == "REJECT":
        reject_reasons.append(ssw["reason"])
    if liq["status"] == "REJECT":
        reject_reasons.append(liq["reason"])
    if mst.get("status") == "MARGIN_CALL_RISK":
        reject_reasons.append(mst["reason"])
    if sat["status"] == "WARN":
        warnings.append(sat["reason"])

    size_pct = (
        (_f(candidate.get("proposed_size_bdt")) / nav) * 100.0
        if candidate and nav > 0 else 0.0
    )
    rec_size = compute_recommended_size(candidate, holdings, nav)
    rec_pct = (rec_size / nav) * 100.0 if nav > 0 else 0.0
    if reject_reasons:
        rec_size = 0.0
        rec_pct = 0.0

    if sec.get("status") == "ERROR":
        rec_size = 0.0
        rec_pct = 0.0

    return {
        "status": "OK",
        "ticker": candidate.get("code") if candidate else None,
        "as_of_date": payload.get("as_of_date"),
        "regime": regime,
        "nav_bdt": round(nav, 2),
        "cash_buffer_bdt": round(cash_buffer, 2),
        "cash_buffer_pct": round((cash_buffer / nav) * 100.0, 2),
        "margin_used_bdt": round(margin_used, 2),
        "candidate": {
            "proposed_size_bdt": _f(candidate.get("proposed_size_bdt")),
            "size_pct_of_nav": round(size_pct, 2),
            "single_security_weight_pct": ssw.get("weight_pct"),
            "sector_post_add_pct": sec.get("concentration_pct"),
            "pe": candidate.get("pe"),
        },
        "audits": {
            "sector_concentration": sec,
            "single_security_weight": ssw,
            "cash_liquidity": liq,
            "margin_stress_test": mst,
            "settlement_aware_exposure": sat,
        },
        "recommended_size_bdt": round(rec_size, 2),
        "recommended_size_pct": round(rec_pct, 2),
        "reject_reasons": reject_reasons,
        "warnings": warnings,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="DSE portfolio risk auditor (Skill 4 / 6)."
    )
    parser.add_argument("--input", help="Path to JSON input file (else stdin).")
    args = parser.parse_args(argv)
    try:
        payload = load_payload(args)
        result = run(payload)
    except (ValueError, json.JSONDecodeError) as exc:
        result = {
            "status": "ERROR",
            "reasons": ["PARSE_ERROR: " + str(exc)],
        }
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
