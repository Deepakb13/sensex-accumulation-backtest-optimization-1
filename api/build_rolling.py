"""Build the rolling-window robustness table.

For every window length, start a window on the first trading day of every month
(once the 200-day average is warmed up), run all ladders and their matched
benchmarks, and record for each ladder how often it beat its benchmark and where
it ranked among the other ladders.

A win is a window in which the strategy's XIRR is higher than the XIRR of its own
benchmark, the weekly investment of that window's total capital.

    python3 api/build_rolling.py            # writes api/data/rolling.json
"""

import json
import math
import multiprocessing as mp
from bisect import bisect_left, bisect_right
from datetime import date
from pathlib import Path

import backtest as bt
import ladders as lb

HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "rolling.json"

WARMUP = 199  # index of the first day with a 200-day EMA


def xirr_newton(flow_dates, flow_amounts):
    """Newton's method on the same equation as backtest.xirr, with a bisection fallback."""
    n = len(flow_amounts)
    if n < 2:
        return 0.0
    start = flow_dates[0]
    times = [(d - start).days / 365.0 for d in flow_dates]
    T = times[-1]
    final = flow_amounts[-1]
    inv_a = flow_amounts[:-1]
    inv_t = times[:-1]
    rate = 0.10
    for _ in range(40):
        logb = math.log1p(rate)
        disc_T = math.exp(-T * logb)
        f = -final * disc_T
        d = T * final * disc_T / (1.0 + rate)
        for a, t in zip(inv_a, inv_t):
            e = math.exp(-t * logb)
            f += a * e
            d -= t * a * e / (1.0 + rate)
        if d == 0.0:
            break
        nxt = rate - f / d
        if nxt <= -0.9999:
            nxt = (rate - 0.9999) / 2.0
        if abs(nxt - rate) < 1e-9:
            rate = nxt
            break
        rate = nxt
    if not (-0.9999 < rate < 10.0) or math.isnan(rate):
        return bt.xirr(list(zip(flow_dates, flow_amounts)))
    return rate


def window_xirr(amounts, i0, i1, closes, dates):
    capital = 0.0
    units = 0.0
    fd = []
    fa = []
    for i in range(i0, i1 + 1):
        a = amounts[i]
        if a > 0:
            capital += a
            units += a / closes[i]
            fd.append(dates[i])
            fa.append(a)
    if capital <= 0:
        return 0.0
    fd.append(dates[i1])
    fa.append(units * closes[i1])
    return xirr_newton(fd, fa)


def monthly_starts(dates, years, last_index):
    """First trading day of every month whose L-year window fits inside the data."""
    starts = []
    seen = set()
    for i in range(WARMUP, last_index + 1):
        key = (dates[i].year, dates[i].month)
        if key in seen:
            continue
        seen.add(key)
        end = bt.add_years(dates[i], years)
        if end > dates[last_index]:
            break
        starts.append((i, bisect_right(dates, end) - 1))
    return starts


def one_combo(args):
    index, variant, lump = args
    dates, closes, levels, crashes, week_end = bt.build_base(index)
    last = len(closes) - 1
    out = {"lengths": {}}

    amount_sets = [bt.ladder_amounts(l, levels, crashes, week_end, variant, lump) for l in lb.LADDERS]
    flat_week = [1.0 if (week_end[i] and i <= last) else 0.0 for i in range(len(closes))]

    for years in bt.WINDOWS:
        windows = monthly_starts(dates, years, last)
        wins = [0] * len(lb.LADDERS)
        alpha_sum = [0.0] * len(lb.LADDERS)
        alpha_worst = [1e9] * len(lb.LADDERS)
        rank_sum = [0] * len(lb.LADDERS)
        for i0, i1 in windows:
            bench_rate = window_xirr(flat_week, i0, i1, closes, dates)
            alphas = []
            for k, amounts in enumerate(amount_sets):
                rate = window_xirr(amounts, i0, i1, closes, dates)
                alpha = (rate - bench_rate) * 100.0
                alphas.append(alpha)
                alpha_sum[k] += alpha
                if alpha < alpha_worst[k]:
                    alpha_worst[k] = alpha
                if alpha > 0:
                    wins[k] += 1
            order = sorted(range(len(alphas)), key=lambda k: -alphas[k])
            for position, k in enumerate(order, 1):
                rank_sum[k] += position
        n = len(windows)
        out["lengths"][str(years)] = {
            "windows": n,
            "first_start": dates[windows[0][0]].isoformat() if n else None,
            "last_start": dates[windows[-1][0]].isoformat() if n else None,
            "ladders": {
                lb.LADDERS[k]["id"]: {
                    "wins": wins[k],
                    "mean_alpha": round(alpha_sum[k] / n, 3) if n else 0.0,
                    "worst_alpha": round(alpha_worst[k], 3) if n else 0.0,
                    "mean_rank": round(rank_sum[k] / n, 2) if n else 0.0,
                }
                for k in range(len(lb.LADDERS))
            },
        }
    return (index, variant, lump, out)


def main():
    combos = [(index, variant, lump)
              for index in bt.INDICES
              for variant in ("daily", "weekly")
              for lump in (True, False)]
    payload = {}
    with mp.Pool(processes=min(4, mp.cpu_count())) as pool:
        for index, variant, lump, out in pool.imap_unordered(one_combo, combos):
            payload.setdefault(index, {}).setdefault(variant, {})["lump" if lump else "no_lump"] = out
            print("done", index, variant, "lump" if lump else "no_lump", flush=True)
    OUT.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
