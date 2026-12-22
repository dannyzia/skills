#!/usr/bin/env python3
"""
dse-thesis-invalidation / scripts/invalidation_checker.py
==========================================================

Atomic stress-test for any DSE BUY thesis.

Computes:
  - Reward-to-risk geometry (R/R) against the user's stop_loss and target_price.
  - Volume confirmation bands on vol_ratio20.
  - Distance to 50-day high overhead resistance.
  - Trend integrity (close vs MA20 vs MA50).
  - Concrete, mechanically verifiable invalidation triggers.

Stdlib only. Pure deterministic math. No side effects.

Usage:
    python3 invalidation_checker.py --input thesis.json
    cat thesis.json | python3 invalidation_checker.py
"""

import argparse
import json
import math
import sys

REQUIRED_FIELDS = [
    "ticker",
    "verdict",
    "close",
    "stop_loss",
    "target_price",
    "vol_ratio20",
    "high_50",
    "ma_20",
]

#: The anchor the reward:risk geometry is measured from. The verdict's own
#: `_levels` builds the entry band asymmetrically (0.5 x ATR below the close,
#: 0.25 above), so `entry_mid` - not `close` - is the anchor its stop, target
#: and risk_reward hang off, and the stop and target that arrive here were
#: derived from it. Measuring this skill's R/R from the close re-anchors the
#: same levels to a different point, which is how the band-clamped names read
#: differently in two places (§20's recorded leftover; median gap 0.303 on the
#: live archive, worst 92.414).
ANCHOR_FIELD = "entry_mid"

# --- Constants ---------------------------------------------------------------
MIN_RRR = 1.8            # Floor
RRR_ACCEPTABLE_CEIL = 2.5
VOL_CONFIRM_FLOOR = 1.2  # vol_ratio20 >= 1.2 is "adequate"
VOL_CONFIRM_STRONG = 1.8 # >= 1.8 is "strong"
VOL_COLLAPSE = 0.7       # < 0.7 for 3 sessions = collapse

# --- Thesis driver taxonomy --------------------------------------------------
THESIS_DRIVERS = {
    "MOMENTUM_BREAKOUT": "momentum_breakout",
    "MOMENTUM": "momentum_breakout",
    "BREAKOUT": "momentum_breakout",
    "VOLUME_BREAKOUT": "volume_breakout",
    "EMA_ALIGNMENT": "trend_following",
    "TREND_FOLLOWING": "trend_following",
    "SUPERTREND": "trend_following",
    "MEAN_REVERSION": "mean_reversion",
    "VALUE": "value_rerating",
    "VALUE_RERATING": "value_rerating",
}

PRIORITY_ORDER = [
    "volume_breakout",
    "momentum_breakout",
    "trend_following",
    "mean_reversion",
    "value_rerating",
]


def load_payload(args):
    if args.input:
        with open(args.input, "r", encoding="utf-8") as fp:
            return json.load(fp)
    raw = sys.stdin.read()
    if not raw.strip():
        raise ValueError("empty input stream")
    return json.loads(raw)


def classify_thesis(strategy_ids):
    matched = []
    for raw_id in strategy_ids or []:
        norm = str(raw_id).upper().replace(" ", "_").replace("-", "_")
        if norm in THESIS_DRIVERS:
            matched.append(THESIS_DRIVERS[norm])
    if not matched:
        return "unspecified"
    for p in PRIORITY_ORDER:
        if p in matched:
            return p
    return matched[0]


def trend_integrity(close, ma_20, ma_50):
    """Three-tier structural read of close relative to the moving averages."""
    if ma_20 is None or ma_50 is None:
        return "UNKNOWN"
    if close > ma_20 > ma_50:
        return "INTACT_UPTREND"
    if close > ma_20:
        return "PARTIAL_ALIGNMENT"
    if close > ma_50:
        return "WEAKENING"
    return "STRUCTURAL_BREAKDOWN"


def volume_band(vol_ratio):
    if vol_ratio >= VOL_CONFIRM_STRONG:
        return "STRONG_CONFIRMATION"
    if vol_ratio >= VOL_CONFIRM_FLOOR:
        return "ADEQUATE"
    return "LOW_VOLUME_PUMP_RISK"


def reward_to_risk_band(rrr):
    """Returns one of: ASYMMETRIC_FAVORABLE | ACCEPTABLE | UNFAVORABLE_GEOMETRY | DEGENERATE"""
    if rrrr_is_degenerate(rrr):
        return "DEGENERATE"
    if rrr >= RRR_ACCEPTABLE_CEIL:
        return "ASYMMETRIC_FAVORABLE"
    if rrr >= MIN_RRR:
        return "ACCEPTABLE"
    return "UNFAVORABLE_GEOMETRY"


def rrrr_is_degenerate(rrr):
    return rrr is None or (isinstance(rrr, float) and (math.isinf(rrr) or math.isnan(rrr)))


def thesis_press_test(payload):
    missing = [f for f in REQUIRED_FIELDS if f not in payload]
    if missing:
        return {
            "status": "ERROR",
            "reasons": ["MISSING_FIELDS:" + ",".join(missing)],
            "failure_flags": ["MISSING_FIELDS"],
            "disposition": "BLOCKED_AT_GATE",
        }

    ticker = payload["ticker"]
    verdict = str(payload["verdict"]).upper().strip()
    close = float(payload["close"])
    stop_loss = float(payload["stop_loss"])
    target_price = float(payload["target_price"])
    # The anchor is the entry the levels were measured from, when the verdict
    # published it (engine._levels always does); the close is the fallback for
    # payloads that predate the anchor field. Re-anchoring the verdict's own
    # stop and target onto the close measured the same geometry from a
    # different point - two answers for one trade (plan 0018 §20).
    anchor = payload.get(ANCHOR_FIELD)
    anchor = float(anchor) if anchor is not None else close
    vol_ratio = float(payload.get("vol_ratio20") or 0.0)
    high_50 = float(payload.get("high_50") or 0.0)
    ma_20 = float(payload.get("ma_20") or 0.0)
    ma_50 = payload.get("ma_50")
    ma_50 = float(ma_50) if ma_50 is not None else None
    rsi_14 = float(payload.get("rsi_14") or 0.0)
    strategy_ids = payload.get("strategy_ids") or []

    upward = target_price - anchor
    downside = anchor - stop_loss
    if downside > 0:
        rrr = upward / downside
        rrr_str = round(rrr, 2)
        rrr_band = reward_to_risk_band(rrr)
    else:
        # stop_loss is at-or-above the anchor — degenerate setup
        rrr = float("inf")
        rrr_str = "infinite"
        rrr_band = "DEGENERATE"
    anchor_source = ANCHOR_FIELD if payload.get(ANCHOR_FIELD) is not None else "close"

    # Volume
    vol_band = volume_band(vol_ratio)

    # Overhead resistance gap
    if high_50 > 0 and close > 0:
        overhead_pct = ((high_50 - close) / close) * 100.0
    else:
        overhead_pct = None

    # Trend integrity
    trend = trend_integrity(close, ma_20, ma_50)

    # ---- Failure flags --------------------------------------------------
    failure_flags = []
    if rrr_band in ("UNFAVORABLE_GEOMETRY", "DEGENERATE"):
        failure_flags.append("UNFAVORABLE_GEOMETRY (R/R < 1.8 or degenerate stop)")
    if vol_band == "LOW_VOLUME_PUMP_RISK":
        failure_flags.append("LOW_VOLUME_PUMP_RISK (vol_ratio20<1.2 during breakout)")
    if trend == "STRUCTURAL_BREAKDOWN":
        failure_flags.append("STRUCTURAL_BREAKDOWN (close < ma_50)")
    if overhead_pct is not None and overhead_pct < 0:
        failure_flags.append("ABOVE_50D_HIGH (no historic ceiling; trend extension risk)")

    # ---- Invalidation triggers -----------------------------------------
    triggers = []
    triggers.append("Daily close < " + format(stop_loss, ".2f") + " BDT (stop_loss).")
    if ma_20 > 0:
        triggers.append(
            "Two consecutive daily closes below ma_20 ("
            + format(ma_20, ".2f") + " BDT)."
        )
    if verdict == "BUY":
        triggers.append(
            "Volume dries up: vol_ratio20 < "
            + format(VOL_COLLAPSE, ".1f")
            + " for 3+ sessions."
        )
        triggers.append("RSI-14 weekly lower-high breakdown (single-print < 40).")
    if high_50 > 0 and overhead_pct is not None and 0 < overhead_pct <= 5.0:
        triggers.append(
            "Failure to take out 50-day high ("
            + format(high_50, ".2f")
            + " BDT) on a closing basis within 5 sessions."
        )

    # ---- Disposition ----------------------------------------------------
    if not failure_flags:
        disposition = "THESIS_INTACT"
    elif (
        len(failure_flags) == 1
        and failure_flags[0].startswith("UNFAVORABLE_GEOMETRY")
    ):
        disposition = "THESIS_INTACT_BUT_REVIEW_SIZING"
    else:
        disposition = "THESIS_AT_RISK"

    return {
        "status": "OK",
        "thesis_driver": classify_thesis(strategy_ids),
        "strategy_ids": strategy_ids,
        "ticker": ticker,
        "verdict": verdict,
        "metrics": {
            "close": close,
            "rr_anchor": anchor,
            "rr_anchor_source": anchor_source,
            "stop_loss": stop_loss,
            "target_price": target_price,
            "upside_at_target_bdt": round(upward, 2),
            "downside_to_stop_bdt": round(downside, 2),
            "reward_to_risk": rrr_str,
            "vol_ratio20": round(vol_ratio, 2),
            "high_50": high_50,
            "overhead_resistance_distance_pct": (
                round(overhead_pct, 2) if overhead_pct is not None else None
            ),
            "ma_20": ma_20,
            "ma_50": ma_50,
            "rsi_14": rsi_14,
            "trend_status": trend,
        },
        "press_tests": {
            "volume_confirmation": vol_band,
            "reward_to_risk": rrr_band,
            "trend_integrity": trend,
        },
        "failure_flags": failure_flags,
        "invalidation_triggers": triggers,
        "disposition": disposition,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="DSE thesis invalidation checker (Skill 2 / 6)."
    )
    parser.add_argument("--input", help="Path to JSON input file (else stdin).")
    args = parser.parse_args(argv)
    try:
        payload = load_payload(args)
        result = thesis_press_test(payload)
    except (ValueError, json.JSONDecodeError) as exc:
        result = {
            "status": "ERROR",
            "reasons": ["PARSE_ERROR: " + str(exc)],
            "failure_flags": ["PARSE_ERROR"],
            "disposition": "BLOCKED_AT_GATE",
        }
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
