#!/usr/bin/env python3
"""
dse-forensic-accounting / scripts/piotroski_altman.py
======================================================

Atomic forensic accounting audit for DSE securities.

Sub-audits:
  1. Snapshot-derivative Piotroski F-Score (3 of 9 scored on proxies, 5 deferred).
  2. Emerging-Markets Altman Z'-Score proxy (X4 only; X1/X2/X3 not in bundle).
  3. Cash-flow / earnings-quality audit (CFO/NI divergence, NEGATIVE_CFO, etc).
  4. Sponsor / director / institutional ownership audit (BSEC 30% director floor).
  5. Light valuation sanity screen (PE band, P/NAV band).

Stdlib only. Pure deterministic math. No side effects.

Usage:
    python3 piotroski_altman.py --input fundamentals.json
    cat fundamentals.json | python3 piotroski_altman.py
"""

import argparse
import json
import sys

# --- Required input fields ---------------------------------------------------
REQUIRED_FIELDS = [
    "ticker",
    "nocfps",
    "debt_to_equity",
    "director_pct",
    "institute_pct",
    "pe",
    "price_nav",
]

# --- Tunable constants --------------------------------------------------------
NOCFPS_STRONG = 5.0          # >= 5 BDT CFO/share is treated as strong
LEV_FLOOR = 0.5             # debt_to_equity < 0.5 earns the leverage point
DIRECTOR_REGULATORY_MIN = 30.0
INSTITUTE_HIGH_CONVICTION = 25.0
INSTITUTE_THIN_FLOOR = 10.0
SPONSOR_FLOOR = 40.0
PE_DEEP_VALUE = 15.0
PE_REASONABLE = 25.0
PE_MARGIN_CEILING = 40.0    # mirrors Skill 1 BSEC rule
PRICE_NAV_HEALTHY = 3.0
X4_SAFE_ZONE = 2.89
X4_DISTRESS_ZONE = 1.81
EPS_IMPUTE_RATIO_FLOOR = 0.3   # cfo_to_ni < 0.3 -> severe accruals


def load_payload(args):
    if args.input:
        with open(args.input, "r", encoding="utf-8") as fp:
            return json.load(fp)
    raw = sys.stdin.read()
    if not raw.strip():
        raise ValueError("empty input stream")
    return json.loads(raw)


def _f(value, default=0.0):
    """Safe float conversion."""
    if value is None:
        return default
    try:
        v = float(value)
        if v != v:  # NaN
            return default
        return v
    except (TypeError, ValueError):
        return default


# -----------------------------------------------------------------------------
# 1. Piotroski snapshot-derivative
# -----------------------------------------------------------------------------

def piotroski_snapshot(payload):
    """Compute the 3 deterministic Piotroski proxies available in the bundle.
    Returns a transparent record of what was computed and what was deferred.
    """
    components = {}
    deferred = []
    score = 0

    nocfps = _f(payload.get("nocfps"))
    debt_to_equity = _f(payload.get("debt_to_equity"))

    # F1 - ROA > 0 (proxy: nocfps > 0)
    f1 = 1 if nocfps > 0 else 0
    score += f1
    components["F1_ROA_positive_proxy"] = {
        "value": round(nocfps, 2),
        "score": f1,
        "basis": "nocfps>0",
    }

    # F2 - CFO > NI  (handled in cash-flow sub-audit; flagged here for completeness)
    deferred.append({
        "id": "F2_CFO_gt_NI",
        "reason": "Computed in cash_flow_quality sub-audit; see cfo_to_ni_ratio.",
    })

    # F3 - ROA change YoY
    deferred.append({
        "id": "F3_ROA_change_YoY",
        "reason": "Prior-period balance sheet not in live feed.",
    })

    # F4 - CFO strength proxy
    f4 = 1 if nocfps >= NOCFPS_STRONG else 0
    score += f4
    components["F4_accruals_proxy"] = {
        "value": round(nocfps, 2),
        "score": f4,
        "basis": "nocfps>=" + format(NOCFPS_STRONG, ".1f") + " BDT",
    }

    # F5 - Lower leverage
    f5 = 1 if debt_to_equity < LEV_FLOOR else 0
    score += f5
    components["F5_low_leverage"] = {
        "value": round(debt_to_equity, 2),
        "score": f5,
        "basis": "debt_to_equity<" + format(LEV_FLOOR, ".2f"),
    }

    # F6 - F9 - deferred
    deferred.append({"id": "F6_current_ratio_change", "reason": "Not in live feed."})
    deferred.append({"id": "F7_no_dilution", "reason": "Share count history not in live feed."})
    deferred.append({"id": "F8_gross_margin_trend", "reason": "Revenue / COGS not in live feed."})
    deferred.append({"id": "F9_asset_turnover_trend", "reason": "Revenue / total assets history not in live feed."})

    return {
        "score_observed": score,
        "score_computed_out_of": 3,
        "components": components,
        "deferred_components": deferred,
        "label": "SNAPSHOT_PARTIAL_PIOTROSKI",
        "warning": (
            "3 of the 9 canonical Piotroski tests are scored here, all on proxies: "
            "F1_ROA_positive_proxy, F4_accruals_proxy and F5_low_leverage. F2 "
            "(CFO > NI) is answered separately in cash_flow_quality.cfo_to_ni_ratio. "
            "F3, F6, F7, F8 and F9 (5) are genuinely deferred: the live feed "
            "carries no year-over-year balance sheet, share count or revenue "
            "history. This score is deliberately not normalised to 9 — the three "
            "proxies are not a representative sample of the other six."
        ),
    }


# -----------------------------------------------------------------------------
# 2. Altman Z' (EM) - X4 proxy
# -----------------------------------------------------------------------------

def altman_em_x4_proxy(payload):
    """Compute only X4 = book equity / total liabilities = 1 / debt_to_equity.
    X1/X2/X3 require working capital, retained earnings, EBIT, total assets.
    """
    debt_to_equity = _f(payload.get("debt_to_equity"))
    if debt_to_equity < 0:
        return {
            "x4_book_to_liabilities": None,
            "x4_component_only": True,
            "safe_zone_threshold": X4_SAFE_ZONE,
            "data_quality_flag": "NEGATIVE_DEBT_TO_EQUITY (negative equity is itself a distress signal)",
            "verdict": "POSSIBLE_DISTRESS_SIGNAL",
            "warning": (
                "Debt/equity is negative (technical insolvency). Full Altman Z' "
                "cannot be computed from the live feed."
            ),
        }
    if debt_to_equity == 0:
        return {
            "x4_book_to_liabilities": "infinite",
            "x4_component_only": True,
            "safe_zone_threshold": X4_SAFE_ZONE,
            "verdict": "LIKELY_SOLVENT",
            "warning": "Zero debt; X4 effectively infinite. X1/X2/X3 deferred.",
        }

    x4 = 1.0 / debt_to_equity
    if x4 > X4_SAFE_ZONE:
        verdict = "LIKELY_SOLVENT"
    elif x4 < X4_DISTRESS_ZONE:
        verdict = "POSSIBLE_DISTRESS_SIGNAL"
    else:
        verdict = "GREY_ZONE"

    return {
        "x4_book_to_liabilities": round(x4, 2),
        "x4_component_only": True,
        "safe_zone_threshold": X4_SAFE_ZONE,
        "distress_zone_threshold": X4_DISTRESS_ZONE,
        "verdict": verdict,
        "warning": (
            "Computed on X4 only. Full Altman Z'-Score requires 4 components; "
            "balance sheet items not in live feed."
        ),
    }


# -----------------------------------------------------------------------------
# 3. Cash-flow quality
# -----------------------------------------------------------------------------

def cash_flow_quality(payload):
    """Audit CFO vs reported earnings divergence."""
    nocfps = _f(payload.get("nocfps"))
    eps = payload.get("eps")
    close = payload.get("close")
    pe = _f(payload.get("pe"))

    flags = []

    if eps is None:
        if close is not None and pe > 0:
            eps_imputed = _f(close) / pe
            eps_source = "imputed_from_close_over_pe"
        else:
            return {
                "nocfps": round(nocfps, 2),
                "eps_implied": None,
                "eps_source": "unavailable",
                "cfo_to_ni_ratio": None,
                "flags": ["EPS_AND_PE_UNAVAILABLE: cash-flow ratio indeterminate."],
            }
    else:
        eps_imputed = _f(eps)
        eps_source = "bundle"

    if eps_imputed is not None and eps_imputed > 0 and nocfps > 0:
        cfo_to_ni = nocfps / eps_imputed
        if cfo_to_ni < EPS_IMPUTE_RATIO_FLOOR:
            flags.append(
                "CFO_TO_NI_DIVERGENCE: CFO/Earnings = "
                + format(cfo_to_ni, ".2f")
                + " (<" + format(EPS_IMPUTE_RATIO_FLOOR, ".2f")
                + "). Severe accruals / one-off earnings."
            )
        elif cfo_to_ni < 1.0:
            flags.append(
                "CFO_TO_NI_BELOW_PARITY: CFO/Earnings = "
                + format(cfo_to_ni, ".2f")
                + " (<1.0). Earnings quality suspect."
            )
        else:
            flags.append(
                "CFO_QUALITY_HIGH: CFO/Earnings = "
                + format(cfo_to_ni, ".2f")
                + " (>=1.0). Cash-backed earnings."
            )
    elif eps_imputed is not None and eps_imputed > 0 and nocfps <= 0:
        flags.append(
            "EARNINGS_NO_CASH: Reported EPS positive but CFO/share non-positive. "
            "Classic accruals red flag."
        )
        cfo_to_ni = None
    elif eps_imputed is not None and eps_imputed <= 0:
        # Loss-making company; cfo>0 is unambiguously a positive
        if nocfps > 0:
            flags.append("LOSS_MAKER_WITH_CASH: Loss on paper, cash generation positive.")
            cfo_to_ni = None
        else:
            flags.append("LOSS_MAKER_NO_CASH: No earnings, no cash. Distress.")
            cfo_to_ni = None
    else:
        cfo_to_ni = None

    if nocfps < 0 and "NEGATIVE_CFO" not in " ".join(flags):
        flags.append("NEGATIVE_CFO: Operating cash flow per share is negative.")

    if not flags:
        flags.append("NO_CASH_QUALITY_RED_FLAGS")

    return {
        "nocfps": round(nocfps, 2),
        "eps_implied": round(eps_imputed, 2) if eps_imputed is not None else None,
        "eps_source": eps_source,
        "cfo_to_ni_ratio": round(cfo_to_ni, 2) if cfo_to_ni is not None else None,
        "flags": flags,
    }


# -----------------------------------------------------------------------------
# 4. Sponsor audit
# -----------------------------------------------------------------------------

def sponsor_audit(payload):
    director_pct = _f(payload.get("director_pct"))
    institute_pct = _f(payload.get("institute_pct"))
    flags = []

    if director_pct < DIRECTOR_REGULATORY_MIN:
        flags.append(
            "DIRECTOR_OWNERSHIP_LOW: director_pct="
            + format(director_pct, ".1f")
            + "% below 30% BSEC board-minimum ownership guidance."
        )
    else:
        flags.append("DIRECTOR_OWNERSHIP_ADEQUATE")

    if institute_pct >= INSTITUTE_HIGH_CONVICTION:
        flags.append("INSTITUTIONAL_HIGH_CONVICTION")
    elif institute_pct < INSTITUTE_THIN_FLOOR:
        flags.append(
            "INSTITUTIONAL_THIN_FLOOR: institute_pct="
            + format(institute_pct, ".1f")
            + "% below 10%; thin liquidity buffer."
        )

    combined = director_pct + institute_pct
    if combined > 100.0:
        combined_clamped = 100.0
        flags.append("DATA_QUALITY_FLAG: combined sponsor >100% clamped to 100%")
    else:
        combined_clamped = combined

    if combined_clamped < SPONSOR_FLOOR:
        flags.append(
            "SPONSOR_FLOOR_WEAK: combined director+inst="
            + format(combined_clamped, ".1f")
            + "% < 40%."
        )
    else:
        flags.append("SPONSOR_FLOOR_SOLID")

    return {
        "director_pct": round(director_pct, 2),
        "institute_pct": round(institute_pct, 2),
        "combined_sponsor_floor_pct": round(combined_clamped, 2),
        "flags": flags,
    }


# -----------------------------------------------------------------------------
# 5. Valuation screen
# -----------------------------------------------------------------------------

def valuation_screen(payload):
    pe = _f(payload.get("pe"))
    price_nav = _f(payload.get("price_nav"))
    notes = []

    if pe <= 0:
        notes.append("PE_NON_POSITIVE: trailing earnings negative or zero.")
    elif pe <= PE_DEEP_VALUE:
        notes.append("DEEP_VALUE_PE: PE<=" + format(PE_DEEP_VALUE, ".1f") + " (deep-value band).")
    elif pe <= PE_REASONABLE:
        notes.append("REASONABLE_PE: PE in 15-25 fair-value band.")
    elif pe <= PE_MARGIN_CEILING:
        notes.append("GROWTHY_PE: PE in 25-40 growth band; quality-of-earnings matters.")
    else:
        notes.append(
            "GROWTHY_EXPENSIVE: PE>" + format(PE_MARGIN_CEILING, ".1f")
            + ". Excluded from BSEC 2025 margin eligibility."
        )

    if price_nav <= 0:
        notes.append("PRICE_NAV_INVALID.")
    elif price_nav <= 1.0:
        notes.append("BELOW_BOOK: P/NAV<=1.0 trading at discount to NAV.")
    elif price_nav <= PRICE_NAV_HEALTHY:
        notes.append("REASONABLE_BOOK_PREMIUM: P/NAV in 1.0-" + format(PRICE_NAV_HEALTHY, ".1f") + " band.")
    else:
        notes.append(
            "PREMIUM_TO_BOOK: P/NAV>"
            + format(PRICE_NAV_HEALTHY, ".1f")
            + " elevated; verify ROE supports it."
        )

    return {
        "pe": pe,
        "price_nav": price_nav,
        "notes": notes,
    }


# -----------------------------------------------------------------------------
# Master composite
# -----------------------------------------------------------------------------

def run(payload):
    missing = [f for f in REQUIRED_FIELDS if f not in payload]
    if missing:
        return {
            "status": "ERROR",
            "reasons": ["MISSING_FIELDS:" + ",".join(missing)],
        }

    piotroski = piotroski_snapshot(payload)
    altman = altman_em_x4_proxy(payload)
    cfo = cash_flow_quality(payload)
    sponsor = sponsor_audit(payload)
    val = valuation_screen(payload)

    red_flags = []
    if piotroski["score_observed"] <= 1:
        red_flags.append("PIOTROSKI_WEAK")
    if altman["verdict"] == "POSSIBLE_DISTRESS_SIGNAL":
        red_flags.append("ALTMAN_DISTRESS_PROXY")
    cfo_flag_blob = " ".join(cfo["flags"])
    if (
        "EARNINGS_NO_CASH" in cfo_flag_blob
        or "CFO_TO_NI_DIVERGENCE" in cfo_flag_blob
        or "NEGATIVE_CFO" in cfo_flag_blob
        or "LOSS_MAKER_NO_CASH" in cfo_flag_blob
    ):
        red_flags.append("CASH_FLOW_RED_FLAG")
    sponsor_flag_blob = " ".join(sponsor["flags"])
    if "DIRECTOR_OWNERSHIP_LOW" in sponsor_flag_blob and "SPONSOR_FLOOR_WEAK" in sponsor_flag_blob:
        red_flags.append("SPONSOR_WEAK")

    if not red_flags:
        disposition = "FUNDAMENTAL_BACKED"
    elif len(red_flags) == 1 and red_flags[0] in ("PIOTROSKI_WEAK", "SPONSOR_WEAK"):
        disposition = "FUNDAMENTAL_NEUTRAL"
    else:
        disposition = "FUNDAMENTAL_DISTRESS_RISK"

    return {
        "status": "OK",
        "ticker": payload.get("ticker"),
        "as_of_date": payload.get("as_of_date"),
        "piotroski": piotroski,
        "altman": altman,
        "cash_flow_quality": cfo,
        "sponsor_audit": sponsor,
        "valuation_screen": val,
        "red_flags": red_flags,
        "disposition": disposition,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="DSE forensic accounting audit (Skill 3 / 6)."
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
