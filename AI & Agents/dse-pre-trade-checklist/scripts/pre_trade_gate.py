#!/usr/bin/env python3
"""
dse-pre-trade-checklist / scripts/pre_trade_gate.py
====================================================

Mandatory pre-trade gate for the DSE Trading Assistant.

Constitutional rules enforced (BSEC):
  1. Category Z hard exclusion (no buy, no margin, no verdict published).
  2. No short selling: SELL/TRIM/EXIT without settled holdings -> REJECT, AVOID.
  3. T+2 / T+3 settlement: TRIM of unsettled holdings -> REJECT, HOLD_UNSETTLED.
  4. Upper-circuit chase trap: BUY at >= 98.5% of circuit_up -> REJECT.
  5. BSEC 2025 margin rule: P/E > 40 -> MARGIN_INELIGIBLE warning (gate still passes).
  6. Illiquid execution trap: trades < 50 OR volume < 5000 -> REJECT.

Stdlib only (sys, json, argparse). Pure deterministic math; zero side effects.

Usage:
    python3 pre_trade_gate.py --input bundle.json
    cat bundle.json | python3 pre_trade_gate.py
"""

import argparse
import json
import sys

REQUIRED_FIELDS = [
    "ticker",
    "as_of_date",
    "verdict",
    "holding_quantity",
    "is_settled",
    "category",
    "close",
    "circuit_up",
    "pe",
    "trades",
    "volume",
]

ILLIQUID_TRADES_THRESHOLD = 50
ILLIQUID_VOLUME_THRESHOLD = 5000
CHASE_TRAP_RATIO = 0.985
BSEC_MARGIN_PE_CEILING = 40.0

SELL_LIKE = {"SELL", "TRIM", "EXIT"}


def load_payload(args):
    """Load JSON from --input file or stdin. Raises on empty / malformed."""
    if args.input:
        with open(args.input, "r", encoding="utf-8") as fp:
            return json.load(fp)
    raw = sys.stdin.read()
    if not raw.strip():
        raise ValueError("empty input stream")
    return json.loads(raw)


def _strict_bool(value, default=False):
    """Parse a JSON boolean strictly.

    `bool("false")` is `True` in Python, so a feed that stringifies its
    booleans silently switches a settlement gate off. A string must spell a real
    boolean; anything this cannot confidently read as true falls back to
    `default` rather than Python truthiness. `default=False` is deliberate and
    fail-closed: `is_settled` gates a sell, and the safe failure mode for an
    ambiguous settlement signal is to block the sell, not permit it.
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        v = value.strip().lower()
        if v in ("true", "1", "yes"):
            return True
        if v in ("false", "0", "no", ""):
            return False
        return default
    if value is None:
        return default
    return bool(value)


def run_gate(payload):
    """Execute the six hard checks and return the gate envelope."""
    missing = [f for f in REQUIRED_FIELDS if f not in payload]
    if missing:
        return {
            "status": "REJECT",
            "verdict_override": None,
            "reasons": ["MISSING_FIELDS:" + ",".join(missing)],
            "warnings": [],
            "meta": _meta(payload),
        }

    verdict = str(payload["verdict"]).upper().strip()
    category = str(payload["category"]).upper().strip()
    close = float(payload["close"])
    circuit_up = float(payload["circuit_up"])
    pe = float(payload["pe"])
    trades = int(payload["trades"])
    volume = int(payload["volume"])
    holding_quantity = int(payload["holding_quantity"])
    is_settled = _strict_bool(payload.get("is_settled"), default=False)

    reasons = []
    warnings = []
    verdict_override = None

    # ---------- Check 1: Category Z exclusion ----------
    if category == "Z":
        reasons.append(
            "CATEGORY_Z_EXCLUDED: Category Z securities are non-compliant / "
            "distressed. BSEC prohibits buy and margin eligibility."
        )

    # ---------- Check 2: No-short rule ----------
    if verdict in SELL_LIKE and holding_quantity <= 0:
        reasons.append(
            "NO_SHORT_RULE: verdict=" + verdict + " issued on a flat position "
            "(holding_quantity=" + str(holding_quantity) + "). BSEC prohibits "
            "naked shorting on DSE."
        )
        verdict_override = "AVOID"

    # ---------- Check 3: T+2 / T+3 settlement ----------
    if (
        verdict in {"SELL", "TRIM"}
        and holding_quantity > 0
        and not is_settled
    ):
        reasons.append(
            "HOLD_UNSETTLED: holding_quantity=" + str(holding_quantity)
            + " but is_settled=False. T+2 (cat A/B/N) or T+3 (cat Z) settlement "
            "not yet cleared; cannot exit."
        )
        # Up-priority over AVOID if both apply
        verdict_override = "HOLD_UNSETTLED"

    # ---------- Check 4: Upper-circuit chase trap (BUY only) ----------
    if verdict == "BUY" and circuit_up > 0:
        ceiling = circuit_up * CHASE_TRAP_RATIO
        if close >= ceiling:
            reasons.append(
                "UPPER_CIRCUIT_CHASE: close="
                + format(close, ".2f")
                + " within 1.5% of circuit_up="
                + format(circuit_up, ".2f")
                + " (ceiling="
                + format(ceiling, ".2f")
                + "). Buying at the ceiling risks immediate reversal."
            )

    # ---------- Check 5: BSEC 2025 margin ineligibility ----------
    # Warning only — gate still passes; cash account is mandatory.
    if pe > BSEC_MARGIN_PE_CEILING:
        warnings.append(
            "MARGIN_INELIGIBLE: PE="
            + format(pe, ".2f")
            + " exceeds BSEC 2025 threshold ("
            + format(BSEC_MARGIN_PE_CEILING, ".1f")
            + "). Cash account mandatory; margin account prohibited."
        )

    # ---------- Check 6: Illiquid execution trap ----------
    if trades < ILLIQUID_TRADES_THRESHOLD or volume < ILLIQUID_VOLUME_THRESHOLD:
        reasons.append(
            "ILLIQUID_EXECUTION: trades="
            + str(trades)
            + " (<" + str(ILLIQUID_TRADES_THRESHOLD) + ") OR volume="
            + str(volume)
            + " (<" + str(ILLIQUID_VOLUME_THRESHOLD)
            + "). Gap-risk execution in DSE order book."
        )

    # ---------- Off-hours advisory ----------
    as_of = str(payload.get("as_of_date", ""))
    if len(as_of) != 10 or as_of[4] != "-" or as_of[7] != "-":
        warnings.append(
            "OFF_HOURS_ACK: as_of_date '" + as_of + "' not YYYY-MM-DD; "
            "treating as off-hours / stale."
        )

    status = "PASS" if not reasons else "REJECT"
    return {
        "status": status,
        "verdict_override": verdict_override,
        "reasons": reasons,
        "warnings": warnings,
        "meta": _meta(payload, verdict_override, status),
    }


def _meta(payload, verdict_override=None, status=None):
    return {
        "ticker": payload.get("ticker"),
        "as_of_date": payload.get("as_of_date"),
        "original_verdict": str(payload.get("verdict", "")).upper(),
        "verdict_override": verdict_override,
        "status": status,
        "checks_executed": [
            "CATEGORY_Z",
            "NO_SHORT_RULE",
            "HOLD_UNSETTLED",
            "CHASE_TRAP",
            "MARGIN_PE",
            "ILLIQUID_EXECUTION",
            "OFF_HOURS",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="DSE pre-trade gate (Skill 1 / 6)."
    )
    parser.add_argument(
        "--input",
        help="Path to JSON input file (else read from stdin).",
    )
    args = parser.parse_args(argv)
    try:
        payload = load_payload(args)
        result = run_gate(payload)
    except (ValueError, json.JSONDecodeError) as exc:
        result = {
            "status": "REJECT",
            "verdict_override": None,
            "reasons": ["PARSE_ERROR: " + str(exc)],
            "warnings": [],
            "meta": {"error_class": type(exc).__name__},
        }
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
