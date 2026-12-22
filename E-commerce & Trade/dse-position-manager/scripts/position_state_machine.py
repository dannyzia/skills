#!/usr/bin/env python3
"""
dse-position-manager / scripts/position_state_machine.py
========================================================

Active holding-aware state machine for open DSE positions.

States (deterministic precedence, first match wins):
  - NO_POSITION        : holding_quantity <= 0
  - HOLD_UNSETTLED     : unsettled holding + proposed sell action
  - FULL_EXIT          : close < stop_loss OR structural breakdown
  - TRIM_EXHAUSTION    : target hit OR RSI blow-off OR circuit-up touch
  - TIGHTEN_STOP_BREAK_EVEN : unrealized PnL >= 5% and stop below breakeven floor
  - HOLD_TREND_INTACT  : close > ma_20, RSI 50..70, MACD positive
  - MONITOR            : fallback

Stdlib only. Pure deterministic. No side effects.

Usage:
    python3 position_state_machine.py --input position.json
    cat position.json | python3 position_state_machine.py
"""

import argparse
import json
import sys

REQUIRED_FIELDS = [
    "ticker",
    "holding_quantity",
    "avg_cost",
    "is_settled",
    "close",
    "rsi_14",
    "stop_loss",
    "ma_20",
]

# Tunables
TRIM_QTY_PCT_EXHAUSTION = 30.0     # trim 30% on exhaustion
EXIT_QTY_PCT_FULL = 100.0
BREAKEVEN_TRIGGER_PCT = 5.0        # P&L >= +5% triggers breakeven
BREAKEVEN_LOCK_PCT = 0.008         # 0.4% commission + 0.4% lock = 0.8%
RSI_OVERBOUGHT = 75.0
RSI_OVERSOLD_STRUCT = 35.0
RSI_LOWERBAND = 50.0
RSI_UPPERBAND = 70.0
VOL_SHRINK = 0.8
CIRCUIT_CHASE_RATIO = 0.985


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


def emit_state(payload):
    missing = [f for f in REQUIRED_FIELDS if f not in payload]
    if missing:
        return {
            "status": "ERROR",
            "reasons": ["MISSING_FIELDS:" + ",".join(missing)],
        }

    ticker = payload["ticker"]
    holding_quantity = int(payload.get("holding_quantity") or 0)
    avg_cost = _f(payload.get("avg_cost"))
    is_settled = _strict_bool(payload.get("is_settled"), default=False)
    close = _f(payload.get("close"))
    rsi = _f(payload.get("rsi_14"))
    stop_loss = _f(payload.get("stop_loss"))
    ma_20 = _f(payload.get("ma_20"))
    # Deliberately not `_f()`'s 0.0 default: an absent `ma_50` must stay `None`
    # so the structural-break clause below can tell "not supplied" from a real
    # value. Coercing it to 0.0 made `ma_50 is None` permanently false and
    # `close < 0.0` permanently false, so that exit path could never fire.
    # `_f(..., default=None)` keeps the tolerant coercion of an unparseable
    # string without inventing a price for a value that was never supplied.
    ma_50 = _f(payload.get("ma_50"), default=None)
    macd_hist = _f(payload.get("macd_hist"))
    vol_ratio = _f(payload.get("vol_ratio20"))
    target_price = _f(payload.get("target_price"))
    circuit_up = _f(payload.get("circuit_up"))
    circuit_down = _f(payload.get("circuit_down"))

    warnings = []

    if avg_cost <= 0:
        return {
            "status": "ERROR",
            "reasons": ["AVG_COST_INVALID (must be > 0)"],
        }

    # ---- NO_POSITION short-circuit
    if holding_quantity <= 0:
        return {
            "status": "NO_POSITION",
            "ticker": ticker,
            "as_of_date": payload.get("as_of_date"),
            "state": "NO_POSITION",
            "pre_state": "NO_POSITION",
            "action_required": False,
            "transaction_recommended": "HOLD",
            "rationale_code": "NO_OPEN_POSITION",
            "is_settled": is_settled,
            "metrics": _metrics(payload, avg_cost, close, rsi, ma_20, ma_50, macd_hist, vol_ratio, stop_loss, target_price),
            "breakeven": {"eligible": False, "reason": "NO_POSITION"},
            "tightened_already": False,
            "recommendation": {
                "action": "HOLD",
                "new_stop_loss_bdt": stop_loss,
                "trim_qty_pct": 0.0,
                "exit_qty_pct": 0.0,
                "next_review": "next_session_open",
            },
            "warnings": warnings,
        }

    # ---- Compute key metrics
    unrealized_pnl_pct = (
        ((close - avg_cost) / avg_cost) * 100.0 if avg_cost > 0 else 0.0
    )
    unrealized_pnl_bdt = (close - avg_cost) * holding_quantity
    breakeven_floor = avg_cost * (1.0 + BREAKEVEN_LOCK_PCT)
    distance_to_stop_pct = (
        ((close - stop_loss) / close) * 100.0 if close > 0 else 0.0
    )
    distance_to_target_pct = (
        ((target_price - close) / close) * 100.0
        if target_price > 0 and close > 0 else None
    )

    # ---- Evaluate from highest to lowest precedence
    state = "MONITOR"
    rationale_code = "WITHIN_TOLERANCE"
    action_required = False
    transaction_recommended = "HOLD"
    trim_qty_pct = 0.0
    exit_qty_pct = 0.0
    breakeven_eligible = False
    breakeven_reason = ""
    new_stop_loss_bdt = stop_loss
    tightened_already = False

    # 1) FULL_EXIT — close < stop_loss OR structural breakdown
    # A missing `ma_50` must not veto the check: an unknown long-term average is
    # not evidence the trend held, and a risk gate's safe failure mode is the
    # protective one.
    structural_break = (
        close < ma_20 and (ma_50 is None or close < ma_50) and rsi < RSI_OVERSOLD_STRUCT
    )
    if close < stop_loss or structural_break:
        state = "FULL_EXIT"
        rationale_code = "STOP_BROKEN_AND_SETTLED" if close < stop_loss else "STRUCTURAL_BREAKDOWN"
        action_required = True
        if is_settled:
            transaction_recommended = "EXIT"
            exit_qty_pct = EXIT_QTY_PCT_FULL
        else:
            # T+2 / T+3 not yet cleared -> downgrade but keep state for audit
            transaction_recommended = "HOLD_UNSETTLED"
            exit_qty_pct = 0.0
            warnings.append(
                "FULL_EXIT_BLOCKED_BY_SETTLEMENT: holding_quantity="
                + str(holding_quantity) + " but is_settled=False. T+2/T+3 not cleared."
            )
    # 2) TRIM_EXHAUSTION
    elif target_price > 0 and close >= target_price:
        state = "TRIM_EXHAUSTION"
        rationale_code = "TARGET_HIT"
        action_required = True
        if is_settled:
            transaction_recommended = "TRIM"
            trim_qty_pct = TRIM_QTY_PCT_EXHAUSTION
        else:
            transaction_recommended = "HOLD_UNSETTLED"
            warnings.append(
                "TRIM_BLOCKED_BY_SETTLEMENT: target hit but holding is T+2/T+3 unsettled."
            )
    elif rsi > RSI_OVERBOUGHT and vol_ratio < VOL_SHRINK:
        state = "TRIM_EXHAUSTION"
        rationale_code = "RSI_OVERBOUGHT_VOLUME_SHRINK"
        action_required = True
        if is_settled:
            transaction_recommended = "TRIM"
            trim_qty_pct = TRIM_QTY_PCT_EXHAUSTION
        else:
            transaction_recommended = "HOLD_UNSETTLED"
            warnings.append("TRIM_BLOCKED_BY_SETTLEMENT: exhaustion signal but holding unsettled.")
    elif circuit_up > 0 and close >= circuit_up * CIRCUIT_CHASE_RATIO:
        state = "TRIM_EXHAUSTION"
        rationale_code = "UPPER_CIRCUIT_TOUCH"
        action_required = True
        if is_settled:
            transaction_recommended = "TRIM"
            trim_qty_pct = TRIM_QTY_PCT_EXHAUSTION
        else:
            transaction_recommended = "HOLD_UNSETTLED"
            warnings.append("TRIM_BLOCKED_BY_SETTLEMENT: ceiling touch but holding unsettled.")
    # 3) TIGHTEN_STOP_BREAK_EVEN
    elif (
        unrealized_pnl_pct >= BREAKEVEN_TRIGGER_PCT
        and stop_loss < breakeven_floor
    ):
        state = "TIGHTEN_STOP_BREAK_EVEN"
        rationale_code = "PNL_OVER_5PCT_AND_STOP_BELOW_FLOOR"
        action_required = True
        transaction_recommended = "ADJUST_STOP"
        new_stop_loss_bdt = round(breakeven_floor, 2)
        breakeven_eligible = True
        breakeven_reason = (
            "P&L=" + format(unrealized_pnl_pct, ".2f")
            + "%>=5%; raising stop from " + format(stop_loss, ".2f")
            + " -> " + format(breakeven_floor, ".2f") + " BDT"
        )
    # 4) HOLD_TREND_INTACT
    elif (
        close > ma_20
        and RSI_LOWERBAND <= rsi <= RSI_UPPERBAND
        and (macd_hist > 0 or macd_hist == 0)
    ):
        state = "HOLD_TREND_INTACT"
        rationale_code = "TREND_OK"
        action_required = False
        transaction_recommended = "HOLD"

    # Final breakeven block — even if not in TIGHTEN_STOP path, document.
    if not breakeven_eligible:
        if unrealized_pnl_pct < BREAKEVEN_TRIGGER_PCT:
            breakeven_reason = (
                "P&L=" + format(unrealized_pnl_pct, ".2f")
                + "% < +" + format(BREAKEVEN_TRIGGER_PCT, ".1f") + "% trigger"
            )
        elif stop_loss >= breakeven_floor:
            breakeven_reason = (
                "STOP_LOSS_ALREADY_HIGHER_THAN_BREAKEVEN_FLOOR ("
                + format(stop_loss, ".2f") + " >= " + format(breakeven_floor, ".2f") + ")"
            )
        else:
            breakeven_reason = "STATE_INELIGIBLE"

    return {
        "status": (
            "OK" if state in {"MONITOR", "HOLD_TREND_INTACT", "TIGHTEN_STOP_BREAK_EVEN"}
            else ("HOLD_UNSETTLED" if transaction_recommended == "HOLD_UNSETTLED" else "OK")
        ),
        "ticker": ticker,
        "as_of_date": payload.get("as_of_date"),
        "state": state,
        "pre_state": state,
        "action_required": action_required,
        "transaction_recommended": transaction_recommended,
        "rationale_code": rationale_code,
        "is_settled": is_settled,
        "metrics": {
            "close": close,
            "avg_cost": avg_cost,
            "holding_quantity": holding_quantity,
            "unrealized_pnl_pct": round(unrealized_pnl_pct, 2),
            "unrealized_pnl_bdt": round(unrealized_pnl_bdt, 2),
            "rsi_14": rsi,
            "ma_20": ma_20,
            "ma_50": ma_50,
            "macd_hist": macd_hist,
            "vol_ratio20": vol_ratio,
            "stop_loss": stop_loss,
            "target_price": target_price,
            "circuit_up": circuit_up,
            "circuit_down": circuit_down,
            "distance_to_stop_pct": round(distance_to_stop_pct, 2),
            "distance_to_target_pct": (
                round(distance_to_target_pct, 2) if distance_to_target_pct is not None else None
            ),
            "breakeven_floor_bdt": round(breakeven_floor, 2),
        },
        "breakeven": {
            "eligible": breakeven_eligible,
            "reason": breakeven_reason,
        },
        "tightened_already": tightened_already,
        "recommendation": {
            "action": transaction_recommended,
            "new_stop_loss_bdt": round(new_stop_loss_bdt, 2),
            "trim_qty_pct": trim_qty_pct,
            "exit_qty_pct": exit_qty_pct,
            "next_review": "next_session_open",
        },
        "warnings": warnings,
    }


def _metrics(payload, avg_cost, close, rsi, ma_20, ma_50, macd_hist, vol_ratio, stop_loss, target_price):
    return {
        "close": close,
        "avg_cost": avg_cost,
        "holding_quantity": int(payload.get("holding_quantity") or 0),
        "unrealized_pnl_pct": round(((close - avg_cost) / avg_cost) * 100.0, 2)
            if avg_cost > 0 else 0.0,
        "unrealized_pnl_bdt": round((close - avg_cost) * (payload.get("holding_quantity") or 0), 2),
        "rsi_14": rsi,
        "ma_20": ma_20,
        "ma_50": ma_50,
        "macd_hist": macd_hist,
        "vol_ratio20": vol_ratio,
        "stop_loss": stop_loss,
        "target_price": target_price,
        "distance_to_stop_pct": round(((close - stop_loss) / close) * 100.0, 2)
            if close > 0 else 0.0,
        "distance_to_target_pct": (
            round(((target_price - close) / close) * 100.0, 2)
            if (target_price and close) else None
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="DSE position state machine (Skill 5 / 6)."
    )
    parser.add_argument("--input", help="Path to JSON input file (else stdin).")
    args = parser.parse_args(argv)
    try:
        payload = load_payload(args)
        result = emit_state(payload)
    except (ValueError, json.JSONDecodeError) as exc:
        result = {
            "status": "ERROR",
            "reasons": ["PARSE_ERROR: " + str(exc)],
        }
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
