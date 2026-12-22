#!/usr/bin/env python3
"""
dse-post-trade-debrief / scripts/debrief_analyzer.py
====================================================

Objective post-mortem analyzer for closed DSE trades.

Three deterministic sub-analyses:
  A. Execution quality (planned vs actual entry/exit slippage).
  B. Invalidation discipline (was the trader process-faithful?).
  C. Outcome attribution (alpha vs beta, sector vs index).

Stdlib only. Pure deterministic. No side effects.

Usage:
    python3 debrief_analyzer.py --input debrief.json
    cat debrief.json | python3 debrief_analyzer.py
"""

import argparse
import json
import sys
from datetime import datetime, timedelta

REQUIRED_FIELDS = {
    "trade": [
        "ticker", "direction", "qty",
        "open_date", "close_date",
        "entry_actual_bdt", "exit_actual_bdt",
        "entry_planned_bdt", "exit_planned_bdt",
    ],
    "invalidation": [
        "expected_trigger", "trigger_fired", "exited_on_trigger",
    ],
    "context": [
        "open_close_index_bdt", "open_close_sector_bdt",
        "stop_loss_bdt", "target_price_bdt",
    ],
}

# Discipline ratings
RATING_EXEMPLARY_LAG = 1        # <= 1 session
RATING_TIMELY_LAG = 2           # <= 2 sessions
RATING_LATE_LAG = 5             # <= 5 sessions  -> else HOPELESS
SLIPPAGE_TIGHT_BPS = 30.0
SLIPPAGE_NORMAL_BPS = 100.0
ATTR_ALPHA_VS_SECTOR = 1.5
ATTR_ALPHA_VS_INDEX = 1.0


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


def _bps_diff(actual, planned):
    if planned == 0:
        return 0.0, 0.0
    delta = actual - planned
    bps = (delta / planned) * 10000.0
    return delta, bps


def dse_sessions_between(d1, d2):
    """Number of DSE sessions between two YYYY-MM-DD dates.
    DSE trades Sunday-Thursday; 5 sessions per week.
    """
    try:
        a = datetime.strptime(d1, "%Y-%m-%d")
        b = datetime.strptime(d2, "%Y-%m-%d")
    except (ValueError, TypeError):
        return None
    if b < a:
        return 0
    days = (b - a).days
    weeks, rem = divmod(days, 7)
    # crude: every 7 days is 5 sessions
    sessions = weeks * 5
    # remaining days — count only Sun-Thu within the remainder window
    cursor = a + timedelta(days=weeks * 7)
    for _ in range(rem):
        cursor = cursor + timedelta(days=1)
        if cursor.weekday() in (6, 0, 1, 2, 3):  # Sun=6, Mon=0, Tue=1, Wed=2, Thu=3
            sessions += 1
    return sessions


def slippage_grade(bps):
    ab = abs(bps)
    if ab <= SLIPPAGE_TIGHT_BPS:
        return "TIGHT"
    if ab <= SLIPPAGE_NORMAL_BPS:
        return "NORMAL"
    return "COSTLY"


def run(payload):
    # ---------- Validate
    missing = []
    for section, fields in REQUIRED_FIELDS.items():
        if section not in payload:
            missing.append(section)
            continue
        for f in fields:
            if f not in payload[section]:
                missing.append(section + "." + f)
    if missing:
        return {"status": "ERROR", "reasons": ["MISSING_FIELDS:" + ",".join(missing)]}

    trade = payload["trade"]
    inv = payload["invalidation"]
    ctx = payload["context"]

    direction = str(trade.get("direction", "LONG")).upper()
    if direction not in ("LONG", "SHORT"):
        return {
            "status": "ERROR",
            "reasons": ["DIRECTION_INVALID: " + direction + " (must be LONG or SHORT)"],
        }
    dir_sign = 1 if direction == "LONG" else -1

    qty = int(trade.get("qty") or 0)
    if qty <= 0:
        return {
            "status": "ERROR",
            "reasons": ["QTY_INVALID: must be > 0"],
        }

    entry_plan = _f(trade.get("entry_planned_bdt"))
    entry_actual = _f(trade.get("entry_actual_bdt"))
    exit_plan = _f(trade.get("exit_planned_bdt"))
    exit_actual = _f(trade.get("exit_actual_bdt"))
    commission_pct = _f(trade.get("broker_commission_pct"), 0.004)

    # ---------- Closure gate
    # A "not yet closed" feed shows an empty close_date and a placeholder
    # `exit_actual_bdt: 0`. Requiring BOTH a populated date and a positive exit
    # price to be absent — rather than either alone — means one sloppy field
    # cannot demote a genuinely closed trade to "provisional". An empty date
    # alone forces STILL_OPEN regardless of the exit price, because a delisting
    # can legitimately settle a position near zero.
    close_date = str(trade.get("close_date") or "").strip()
    trade_is_closed = bool(close_date) and exit_actual > 0
    exit_fill_unusable = bool(close_date) and exit_actual <= 0

    flags = []
    if entry_actual <= 0 or exit_actual <= 0:
        flags.append("DATA_QUALITY_FLAG: entry_actual or exit_actual <= 0.")
    if commission_pct > 0.02:
        flags.append("DATA_QUALITY_FLAG: broker_commission_pct > 2%; treating as warning.")
    if exit_fill_unusable:
        flags.append(
            "DATA_QUALITY_FLAG: close_date is set but exit_actual_bdt <= 0. "
            "No usable exit fill, so no P&L, slippage or attribution is computed."
        )

    # ---------- A. Execution quality and P&L, closed trades only
    # Both blocks read `exit_actual_bdt`. On an unclosed trade that field is a
    # placeholder, not a fill, so every number below would describe an event
    # that never happened. `None` is the honest answer; a computed value is not.
    execution_quality = None
    pnl = None
    execution_grade = None
    net_pnl_pct = None
    sector_used = False
    sector_label = None
    if trade_is_closed:
        entry_d, entry_bps = _bps_diff(entry_actual, entry_plan)
        exit_d, exit_bps = _bps_diff(exit_actual, exit_plan)
        # For LONG, paid-more on entry is adverse (positive bps), got-less on exit adverse too.
        # The _bps_diff above defines adverse as positive on entry and negative on exit.
        # Combined round-trip slippage = entry_bps + (-exit_bps). Higher => worse.
        round_trip_bps = entry_bps - exit_bps  # net of trader benefit on exit

        execution_grade = slippage_grade(round_trip_bps)
        execution_quality = {
            "entry_slippage_bdt": round(entry_d, 2),
            "entry_slippage_bps": round(entry_bps, 2),
            "exit_slippage_bdt": round(exit_actual - exit_plan, 2),
            "exit_slippage_bps": round(exit_bps, 2),
            "round_trip_slippage_bdt": round(entry_d + (exit_actual - exit_plan), 2),
            "round_trip_slippage_bps": round(round_trip_bps, 2),
            "round_trip_slippage_grade": execution_grade,
        }

        # ---------- P&L
        gross_pnl_bdt = (exit_actual - entry_actual) * qty * dir_sign
        commission_bdt = (entry_actual + exit_actual) * qty * commission_pct
        net_pnl_bdt = gross_pnl_bdt - commission_bdt
        net_pnl_pct = (net_pnl_bdt / (entry_actual * qty)) * 100.0 if entry_actual > 0 and qty > 0 else 0.0

        pnl = {
            "gross_pnl_bdt": round(gross_pnl_bdt, 2),
            "commission_bdt": round(commission_bdt, 2),
            "net_pnl_bdt": round(net_pnl_bdt, 2),
            "net_pnl_pct": round(net_pnl_pct, 2),
        }

    # ---------- B. Invalidation discipline
    trigger_fired = bool(inv.get("trigger_fired"))
    exited_on_trigger = bool(inv.get("exited_on_trigger"))
    trigger_date = inv.get("trigger_fired_on_date")

    lag_sessions = None
    if trigger_fired and trigger_date and close_date:
        lag_sessions = dse_sessions_between(str(trigger_date), str(close_date))

    open_date = trade.get("open_date")
    held_sessions = None
    if open_date and close_date:
        held_sessions = dse_sessions_between(str(open_date), str(close_date))

    # Every rating below is a read off the exit price (lag for a triggered exit,
    # distance to stop or target otherwise), so it needs a real fill to mean
    # anything. The first two cases are not the same fact: an absent date means
    # the trade is open, a date with no usable fill means the exit is unreadable.
    if not close_date:
        discipline_rating = "STILL_OPEN"
    elif exit_fill_unusable:
        discipline_rating = "DATA_QUALITY_FLAG"
    elif trigger_fired and exited_on_trigger and lag_sessions is not None:
        if lag_sessions <= RATING_EXEMPLARY_LAG:
            discipline_rating = "EXEMPLARY"
        elif lag_sessions <= RATING_TIMELY_LAG:
            discipline_rating = "TIMELY"
        elif lag_sessions <= RATING_LATE_LAG:
            discipline_rating = "LATE"
        else:
            discipline_rating = "HOPELESS"
    elif trigger_fired and not exited_on_trigger:
        # held through trigger
        discipline_rating = "HOPELESS"
    elif not trigger_fired:
        # Check against target
        stop = _f(ctx.get("stop_loss_bdt"))
        target = _f(ctx.get("target_price_bdt"))
        if exit_actual >= target * 0.99:
            discipline_rating = "TARGET_HIT"
        elif exit_actual <= stop * 1.02:
            discipline_rating = "PREEMPTIVE_STOP"
        else:
            # Did the user exit before trigger fired?
            # Heuristic: if trade held long and exit was on weak signal, it's OVERHOLD.
            if held_sessions is not None and held_sessions > 20 and net_pnl_pct < 0:
                discipline_rating = "OVERHOLD"
            else:
                discipline_rating = "PREEMPTIVE_TRIM"
    else:
        discipline_rating = "STILL_OPEN"

    # ---------- C. Attribution, closed trades only
    # `trade_return_pct` is read off the exit price, so on an unclosed trade an
    # "UNDERPERFORMER" here is an artefact of the placeholder zero, not a
    # finding. The whole block is withheld rather than half-computed.
    attribution = None
    rationale = None
    trade_return_pct = None
    if trade_is_closed:
        trade_return_pct = (
            ((exit_actual - entry_actual) / entry_actual) * 100.0 * dir_sign
            if entry_actual > 0 else 0.0
        )

        idx_open, idx_close = (ctx.get("open_close_index_bdt") or [0.0, 0.0])[0:2]
        index_return_pct = (
            ((idx_close - idx_open) / idx_open) * 100.0
            if idx_open > 0 else 0.0
        )

        sector_dict = ctx.get("open_close_sector_bdt") or {}
        sector_open, sector_close = 0.0, 0.0
        for sec_name, oc in sector_dict.items():
            if isinstance(oc, list) and len(oc) >= 2 and oc[0] and oc[0] > 0:
                sector_open, sector_close = float(oc[0]), float(oc[1])
                sector_label = sec_name
                sector_used = True
                break
        sector_return_pct = (
            ((sector_close - sector_open) / sector_open) * 100.0
            if sector_open > 0 else 0.0
        )

        excess_vs_sector = trade_return_pct - sector_return_pct
        excess_vs_index = trade_return_pct - index_return_pct

        if not sector_used:
            attribution = "INDEX_ONLY_ATTRIBUTION"
            rationale = "Sector benchmark missing; index-only."
        elif excess_vs_sector >= ATTR_ALPHA_VS_SECTOR and excess_vs_index >= ATTR_ALPHA_VS_INDEX:
            attribution = "ALPHA_DRIVEN"
            rationale = (
                "Trade beat sector by " + format(excess_vs_sector, ".2f")
                + "pp and index by " + format(excess_vs_index, ".2f") + "pp."
            )
        elif excess_vs_sector <= -ATTR_ALPHA_VS_SECTOR and excess_vs_index <= -ATTR_ALPHA_VS_INDEX:
            attribution = "UNDERPERFORMER"
            rationale = (
                "Trade lagged sector by " + format(abs(excess_vs_sector), ".2f")
                + "pp and index by " + format(abs(excess_vs_index), ".2f") + "pp."
            )
        elif trade_return_pct > 0 and sector_return_pct > 0 and abs(excess_vs_sector) <= ATTR_ALPHA_VS_SECTOR:
            attribution = "BETA_RIDE"
            rationale = (
                "Trade and sector both positive; excess_vs_sector="
                + format(excess_vs_sector, ".2f") + "pp inside the band. No edge."
            )
        elif trade_return_pct > 0 and sector_return_pct < 0 and excess_vs_sector >= ATTR_ALPHA_VS_SECTOR:
            attribution = "ALPHA_COUNTER_SECTOR"
            rationale = (
                "Trade made money while sector lost; excess_vs_sector="
                + format(excess_vs_sector, ".2f") + "pp."
            )
        else:
            attribution = "MIXED"
            rationale = (
                "Mixed signals: sector " + format(sector_return_pct, ".2f")
                + "%, index " + format(index_return_pct, ".2f")
                + "%, trade " + format(trade_return_pct, ".2f") + "%."
            )

    # ---------- Lessons (deterministic)
    lessons = []
    if discipline_rating == "EXEMPLARY":
        lessons.append("DISCIPLINE_EXEMPLARY: exited within 1 session of trigger firing.")
    elif discipline_rating == "TIMELY":
        lessons.append("DISCIPLINE_OK: exited on the trigger pattern within 2 sessions.")
    elif discipline_rating == "LATE":
        lessons.append("DISCIPLINE_LATE: trigger fired but exit lagged by >2 sessions. Process risk.")
    elif discipline_rating == "HOPELESS":
        lessons.append(
            "DISCIPLINE_HOPELESS: held " + str(lag_sessions if lag_sessions is not None else "many")
            + " sessions after invalidation trigger fired. Document the trap and the cost."
        )
    elif discipline_rating == "PREEMPTIVE_TRIM":
        lessons.append("PREEMPTIVE_TRIM: exited before invalidation fired; verify thesis still valid.")
    elif discipline_rating == "TARGET_HIT":
        lessons.append("TARGET_HIT: exited at/above target. Good process if not leaving runners.")
    elif discipline_rating == "OVERHOLD":
        lessons.append(
            "OVERHOLD: held " + str(held_sessions if held_sessions else "many")
            + " sessions without invalidation; trade went net negative."
        )
    elif discipline_rating == "STILL_OPEN":
        lessons.append("STILL_OPEN: trade not closed; debrief is provisional.")
    elif discipline_rating == "DATA_QUALITY_FLAG":
        lessons.append(
            "EXIT_FILL_UNUSABLE: close_date is set but exit_actual_bdt <= 0. "
            "No P&L, slippage or attribution can be computed for this call."
        )

    # Both checks below read a number only a closed trade can produce; on an
    # unclosed one they are no-ops, not a fabricated lesson.
    if pnl is not None and exit_actual < ctx.get("target_price_bdt", 0) * 0.97 and net_pnl_pct > 0:
        lessons.append(
            "EXIT_PREMATURE: closed "
            + format(ctx.get("target_price_bdt", 0) - exit_actual, ".2f")
            + " BDT before target. Verify the reason was process, not fear."
        )
    if execution_grade == "COSTLY":
        lessons.append(
            "EXEC_COSTLY: round-trip slippage "
            + format(round_trip_bps, ".0f")
            + " bps. Re-quote on next trade."
        )

    if sector_used and attribution == "BETA_RIDE" and net_pnl_pct is not None and net_pnl_pct > 0:
        lessons.append(
            "BETA_RIDE_WIN: trade made money riding sector tape. Don't mistake process for skill."
        )

    # ---------- Outcome classification
    outcome = None
    if net_pnl_pct is not None:
        outcome = "BREAKEVEN"
        if net_pnl_pct > 1.0:
            if attribution == "ALPHA_DRIVEN" or attribution == "ALPHA_COUNTER_SECTOR":
                outcome = "WIN_BY_ALPHA"
            elif attribution == "BETA_RIDE":
                outcome = "WIN_BY_BETA"
            else:
                outcome = "WIN_MIXED"
        elif net_pnl_pct < -1.0:
            if attribution == "UNDERPERFORMER":
                outcome = "LOSS_BY_UNDERPERFORMANCE"
            else:
                outcome = "LOSS_BY_DRAWDOWN"

    # A consumer gates on this one flat field rather than reaching into
    # `invalidations.discipline_rating`, which was never designed to be the sole
    # safety switch it had become.
    if trade_is_closed:
        status = "OK"
    elif close_date:
        status = "DATA_QUALITY_FLAG"
    else:
        status = "STILL_OPEN"

    return {
        "status": status,
        "ticker": trade.get("ticker"),
        "open_date": open_date,
        "close_date": close_date or None,
        "direction": direction,
        "qty": qty,
        "trade_is_closed": trade_is_closed,
        "execution_quality": execution_quality,
        "pnl": pnl,
        "invalidations": {
            "expected_trigger": inv.get("expected_trigger"),
            "trigger_fired": trigger_fired,
            "trigger_fired_on_date": trigger_date,
            "exited_on_trigger": exited_on_trigger,
            "exit_lag_sessions": lag_sessions,
            "held_sessions": held_sessions,
            "discipline_rating": discipline_rating,
        },
        "attribution": (
            None if attribution is None
            else {
                "trade_return_pct": round(trade_return_pct, 2),
                "sector_label": sector_label,
                "sector_return_pct": round(sector_return_pct, 2),
                "index_return_pct": round(index_return_pct, 2),
                "excess_vs_sector_pct": round(excess_vs_sector, 2),
                "excess_vs_index_pct": round(excess_vs_index, 2),
                "attribution": attribution,
                "rationale": rationale,
            }
        ),
        "lessons": lessons,
        "outcome_classification": outcome,
        "flags": flags,
        "disclaimers": [
            "Debrief math is deterministic from bundle inputs; the AI narrative "
            "is a thin wrapper around the numbers above."
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="DSE post-trade debrief (Skill 6 / 6)."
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
