#!/usr/bin/env python3
"""The deep dive's arithmetic, standard library only. Run with `python3 -I stats.py <command> ...`.

  wilson K N                         a rate with its 95% Wilson interval
  twoprop K1 N1 K2 N2                two rates: the difference, its 95% interval, z and two-sided p
  samplesize P1 P2 [--power 0.8]     people per arm to tell P1 from P2 (two-sided, alpha 0.05)
  pricetest --json arms.json         money per viewer per arm, the ratio's interval and P(challenger better)
  mix --csv segments.csv             two groups' rates, raw and adjusted to the same segment mix
  lever --json levers.json           dollars a month for one more point on each lever, ranked

pricetest's JSON (each plan's value is first-year proceeds; a monthly plan gives "monthly_proceeds" and the
script values it at each of --months):
  {"control": {"viewers": 1000, "plans": {
      "yearly":  {"trials": 90, "finished": 40, "paid": 16, "value": 85.0},
      "monthly": {"trials": 110, "finished": 50, "paid": 12, "monthly_proceeds": 8.5}}},
   "challenger": {...}}
mix's CSV: segment,n_a,k_a,n_b,k_b (people and conversions per segment in groups a and b).
lever's JSON: [{"lever": "paywall -> trial", "people_per_month": 7000, "downstream": 0.22, "value_per_payer": 150}]
"""
import csv
import json
import math
import random
import sys

Z95 = 1.959963984540054


def wilson(k, n, z=Z95):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, centre - half, centre + half


def twoprop(k1, n1, k2, n2):
    p1, p2 = k1 / n1, k2 / n2
    pooled = (k1 + k2) / (n1 + n2)
    se0 = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se0 if se0 else float("nan")
    p = math.erfc(abs(z) / math.sqrt(2)) if se0 else float("nan")
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    d = p2 - p1
    return d, d - Z95 * se, d + Z95 * se, z, p


def norm_ppf(q):
    # Acklam's rational approximation, plenty for sample sizes.
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02, 1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02, 6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00, -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00, 3.754408661907416e00]
    if q < 0.02425:
        t = math.sqrt(-2 * math.log(q))
        return (((((c[0] * t + c[1]) * t + c[2]) * t + c[3]) * t + c[4]) * t + c[5]) / ((((d[0] * t + d[1]) * t + d[2]) * t + d[3]) * t + 1)
    if q > 1 - 0.02425:
        return -norm_ppf(1 - q)
    t = q - 0.5
    r = t * t
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * t / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


def samplesize(p1, p2, alpha=0.05, power=0.8):
    za, zb = norm_ppf(1 - alpha / 2), norm_ppf(power)
    pbar = (p1 + p2) / 2
    num = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / (p1 - p2) ** 2)


def plan_value(plan, months):
    return plan["value"] if "value" in plan else plan["monthly_proceeds"] * months


def money_draw(arm, months, rng):
    """One posterior draw of money per viewer: Beta(1+k, 1+n-k) for each plan's trials per viewer and its
    trial -> paid on finished trials; trials still running are valued at the drawn trial -> paid."""
    total = 0.0
    v = arm["viewers"]
    for plan in arm["plans"].values():
        per_viewer = rng.betavariate(1 + plan["trials"], 1 + v - plan["trials"])
        paid = rng.betavariate(1 + plan["paid"], 1 + plan["finished"] - plan["paid"])
        total += per_viewer * paid * plan_value(plan, months)
    return total


def quantiles(xs, qs):
    s = sorted(xs)
    return [s[min(len(s) - 1, int(q * len(s)))] for q in qs]


def pricetest(spec, months_list=(1, 3, 6), sims=100_000, seed=7):
    rng = random.Random(seed)
    names = list(spec)
    a, b = spec[names[0]], spec[names[1]]
    out = []
    for months in months_list:
        ratios, wins, ma, mb = [], 0, [], []
        for _ in range(sims):
            x, y = money_draw(a, months, rng), money_draw(b, months, rng)
            ma.append(x)
            mb.append(y)
            ratios.append(y / x if x else float("inf"))
            wins += y > x
        r = quantiles(ratios, (0.025, 0.5, 0.975))
        out.append({
            "monthly plan kept (months)": months,
            f"{names[0]} per viewer (median)": round(quantiles(ma, (0.5,))[0], 2),
            f"{names[1]} per viewer (median)": round(quantiles(mb, (0.5,))[0], 2),
            f"ratio {names[1]}/{names[0]}": [round(r[1], 3), round(r[0], 3), round(r[2], 3)],
            f"P({names[1]} better)": round(wins / sims, 4),
        })
    return out


def mix(path):
    rows = list(csv.DictReader(open(path)))
    n = sum(int(r["n_a"]) + int(r["n_b"]) for r in rows)
    adj_a = adj_b = var_a = var_b = 0.0
    raw = {"a": [0, 0], "b": [0, 0]}
    for r in rows:
        na, ka, nb, kb = (int(r[k]) for k in ("n_a", "k_a", "n_b", "k_b"))
        w = (na + nb) / n
        pa = ka / na if na else 0.0
        pb = kb / nb if nb else 0.0
        adj_a += w * pa
        adj_b += w * pb
        var_a += w * w * (pa * (1 - pa) / na if na else 0.0)
        var_b += w * w * (pb * (1 - pb) / nb if nb else 0.0)
        raw["a"][0] += ka
        raw["a"][1] += na
        raw["b"][0] += kb
        raw["b"][1] += nb
    se = math.sqrt(var_a + var_b)
    d = adj_b - adj_a
    return {
        "raw a": round(raw["a"][0] / raw["a"][1], 4),
        "raw b": round(raw["b"][0] / raw["b"][1], 4),
        "adjusted a": round(adj_a, 4),
        "adjusted b": round(adj_b, 4),
        "adjusted b - a": [round(d, 4), round(d - Z95 * se, 4), round(d + Z95 * se, 4)],
        "note": "weights: both groups' combined share of each segment (direct standardisation)",
    }


def lever(items):
    rows = []
    for it in items:
        dollars = it["people_per_month"] * 0.01 * it["downstream"] * it["value_per_payer"]
        rows.append({"lever": it["lever"], "$ per month per +1 point": round(dollars)})
    return sorted(rows, key=lambda r: -r["$ per month per +1 point"])


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, args = argv[1], argv[2:]
    if cmd == "wilson":
        p, lo, hi = wilson(int(args[0]), int(args[1]))
        print(f"{p:.1%} [{lo:.1%}–{hi:.1%}] (n={args[1]})")
    elif cmd == "twoprop":
        d, lo, hi, z, p = twoprop(*(int(x) for x in args[:4]))
        print(f"difference {d:+.1%} [{lo:+.1%}, {hi:+.1%}], z {z:.2f}, p {p:.3g}")
    elif cmd == "samplesize":
        power = float(args[args.index("--power") + 1]) if "--power" in args else 0.8
        print(f"{samplesize(float(args[0]), float(args[1]), power=power):,} per arm")
    elif cmd == "pricetest":
        spec = json.load(open(args[args.index("--json") + 1]))
        months = [int(m) for m in args[args.index("--months") + 1].split(",")] if "--months" in args else [1, 3, 6]
        sims = int(args[args.index("--sims") + 1]) if "--sims" in args else 100_000
        print(json.dumps(pricetest(spec, months, sims), indent=1, ensure_ascii=False))
    elif cmd == "mix":
        print(json.dumps(mix(args[args.index("--csv") + 1]), indent=1))
    elif cmd == "lever":
        print(json.dumps(lever(json.load(open(args[args.index("--json") + 1]))), indent=1))
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv)
