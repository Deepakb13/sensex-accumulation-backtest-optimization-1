"""Engine: the EMA-level accumulation strategy, run once per ladder.

Vocabulary: the method under test is the "strategy"; the fixed weekly investment
of the same total capital is the "benchmark".

Every ladder invests the amount that belongs to the deepest EMA level the close
sits below, plus a lump on a fall worse than 2.5%. The benchmark invests the
strategy's own total capital in equal weekly slices at Friday's close, so both
sides put in exactly the same money and the comparison is on return per rupee.

Risk is measured on the account's value per rupee invested, R = value / capital
in. That is the same basis as XIRR: with money going in every trading day and
the account always fully invested in one index, a time-weighted return would
simply reproduce the index and no ladder could be told apart.
"""

import csv
import math
from bisect import bisect_left
from datetime import date
from pathlib import Path

import ladders as ladder_book

DATA_DIR = Path(__file__).resolve().parent / "data"

INDICES = {
    "sensex": {"label": "S&P BSE Sensex", "file": "sensex.csv"},
    "nifty50": {"label": "Nifty 50", "file": "nifty50.csv"},
}

# (EMA period, level index) deepest first: the first one the close sits below wins
DEEPEST_FIRST = [(200, 6), (100, 5), (50, 4), (30, 3), (20, 2), (10, 1)]
LEVEL_EMAS = [None, 10, 20, 30, 50, 100, 200]

CRASH_DROP = -0.025
CRASH_LUMP = 500.0
WINDOWS = (5, 10, 15, 20)
TRADING_DAYS = 252.0

_cache = {}


def load_series(key):
    if key in _cache:
        return _cache[key]
    if key not in INDICES:
        raise ValueError("unknown index: %s" % key)
    path = DATA_DIR / INDICES[key]["file"]
    dates, closes = [], []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            dates.append(date.fromisoformat(row["date"]))
            closes.append(float(row["close"]))
    _cache[key] = (dates, closes)
    return dates, closes


def ema_series(closes, period):
    out = [None] * len(closes)
    if len(closes) < period:
        return out
    alpha = 2.0 / (period + 1)
    out[period - 1] = sum(closes[:period]) / period
    for i in range(period, len(closes)):
        out[i] = closes[i] * alpha + out[i - 1] * (1 - alpha)
    return out


def build_base(key):
    """dates, closes, level per day, crash flag per day, last-of-week flag per day."""
    cache_key = "base:" + key
    if cache_key in _cache:
        return _cache[cache_key]
    dates, closes = load_series(key)
    emas = {period: ema_series(closes, period) for period in LEVEL_EMAS[1:]}
    levels, crashes, week_end = [], [], []
    for i, close in enumerate(closes):
        level = 0
        for period, index in DEEPEST_FIRST:
            value = emas[period][i]
            if value is not None and close < value:
                level = index
                break
        levels.append(level)
        crashes.append(i > 0 and closes[i] / closes[i - 1] - 1 < CRASH_DROP)
        last = i + 1 == len(closes) or dates[i + 1].isocalendar()[:2] != dates[i].isocalendar()[:2]
        week_end.append(last)
    base = (dates, closes, levels, crashes, week_end)
    _cache[cache_key] = base
    return base


def xirr(flows):
    """Annual rate r with sum(amount / (1+r)^t) == final value / (1+r)^T."""
    if len(flows) < 2:
        return 0.0
    start = flows[0][0]
    times = [(d - start).days / 365.0 for d, _ in flows]
    amounts = [a for _, a in flows]
    end_t = times[-1]
    final = amounts[-1]
    invested = list(zip(amounts[:-1], times[:-1]))
    if final <= 0 or not invested:
        return 0.0

    def npv(rate):
        total = final * (1.0 + rate) ** (-end_t)
        for amount, t in invested:
            total -= amount * (1.0 + rate) ** (-t)
        return total

    lo, hi = -0.9999, 10.0
    if npv(lo) < 0 or npv(hi) > 0:
        return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def simulate(amounts, i0, i1, closes, dates):
    """Invest amounts[i] at day i's close; return capital, value, XIRR and the R curve."""
    capital = 0.0
    value = 0.0
    flows = []
    ratios = []
    returns = []
    peak = 0.0
    peak_at = i0
    max_dd = 0.0
    dd_peak = i0
    dd_trough = i0
    underwater = 0
    dd_total = 0.0
    dd_days = 0
    prev_close = closes[i0]
    for i in range(i0, i1 + 1):
        amount = amounts[i]
        value = value * (closes[i] / prev_close) + amount
        prev_close = closes[i]
        capital += amount
        if amount > 0:
            flows.append((dates[i], amount))
        ratio = value / capital if capital > 0 else 1.0
        if ratios:
            returns.append(ratio / ratios[-1] - 1.0)
        else:
            returns.append(0.0)
        ratios.append(ratio)
        if ratio > peak:
            peak = ratio
            peak_at = i
        drawdown = ratio / peak - 1.0 if peak > 0 else 0.0
        if drawdown < 0:
            underwater += 1
            dd_total += drawdown
            dd_days += 1
        if drawdown < max_dd:
            max_dd = drawdown
            dd_peak = peak_at
            dd_trough = i
    if capital > 0:
        flows.append((dates[i1], value))
    rate = xirr(flows) if capital > 0 else 0.0
    return {
        "capital": capital,
        "value": value,
        "xirr": rate,
        "returns": returns,
        "ratios": ratios,
        "max_dd": max_dd,
        "avg_dd": (dd_total / dd_days) if dd_days else 0.0,
        "underwater_pct": (underwater / len(ratios) * 100.0) if ratios else 0.0,
        "dd_peak": dates[dd_peak].isoformat() if max_dd < 0 else None,
        "dd_trough": dates[dd_trough].isoformat() if max_dd < 0 else None,
        "first_flow": flows[0][0].isoformat() if flows else None,
        "last_flow": flows[-1][0].isoformat() if flows else None,
    }


def stdev(values):
    n = len(values)
    if n < 2:
        return 0.0
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / (n - 1)
    return math.sqrt(var)


def beta_of(returns, bench):
    n = min(len(returns), len(bench))
    if n < 2:
        return 0.0
    rs, rb = returns[:n], bench[:n]
    mb = sum(rb) / n
    ms = sum(rs) / n
    cov = sum((rs[i] - ms) * (rb[i] - mb) for i in range(n)) / (n - 1)
    var = sum((v - mb) ** 2 for v in rb) / (n - 1)
    return cov / var if var else 0.0


def risk_block(sim, benchmark_returns, rf_pct):
    returns = sim["returns"]
    sd = stdev(returns) * math.sqrt(TRADING_DAYS) * 100.0
    downs = [r for r in returns if r < 0]
    downside = math.sqrt(sum(r * r for r in downs) / len(returns)) * math.sqrt(TRADING_DAYS) * 100.0 if returns else 0.0
    xirr_pct = sim["xirr"] * 100.0
    excess = xirr_pct - rf_pct
    max_dd_pct = sim["max_dd"] * 100.0
    return {
        "sd": sd,
        "downside": downside,
        "beta": beta_of(returns, benchmark_returns) if benchmark_returns else None,
        "sharpe": (excess / sd) if sd else None,
        "sortino": (excess / downside) if downside else None,
        "calmar": (xirr_pct / abs(max_dd_pct)) if max_dd_pct else None,
        "excess_pp": excess,
    }


def add_years(day, years):
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        return day.replace(year=day.year + years, day=28)


def window_bounds(dates, closes, years):
    i1 = len(closes) - 1
    start = add_years(dates[i1], -int(years))
    i0 = bisect_left(dates, start)
    if i0 >= i1:
        raise ValueError("window longer than the data")
    return i0, i1


def ladder_amounts(ladder, levels, crashes, week_end, variant, lump):
    """Per-day amount for one ladder."""
    weights = ladder["amounts"]
    amounts = []
    for i, level in enumerate(levels):
        amount = weights[level]
        if lump and crashes[i]:
            amount += CRASH_LUMP
        if variant == "weekly" and not week_end[i]:
            amount = 0.0
        amounts.append(amount)
    return amounts


def benchmark_amounts(weeks, per_week, n):
    amounts = [0.0] * n
    for i in weeks:
        amounts[i] = per_week
    return amounts


def run(index, years, variant="daily", lump=True, rf=6.5, ladder_id=None):
    dates, closes, levels, crashes, week_end = build_base(index)
    i0, i1 = window_bounds(dates, closes, years)
    n = len(closes)

    weeks = [i for i in range(i0, i1 + 1) if week_end[i]]
    crash_days = sum(1 for i in range(i0, i1 + 1) if crashes[i])
    level_counts = [0] * 7
    for i in range(i0, i1 + 1):
        level_counts[levels[i]] += 1

    rows = []
    reference = None
    for ladder in ladder_book.LADDERS:
        amounts = ladder_amounts(ladder, levels, crashes, week_end, variant, lump)
        sim = simulate(amounts, i0, i1, closes, dates)
        per_week = sim["capital"] / len(weeks)
        bench_sim = simulate(benchmark_amounts(weeks, per_week, n), i0, i1, closes, dates)
        risk = risk_block(sim, bench_sim["returns"], rf)
        bench_risk = risk_block(bench_sim, sim["returns"], rf)
        alpha = (sim["xirr"] - bench_sim["xirr"]) * 100.0
        if ladder["id"] == "original":
            reference = {
                "name": "Sensex SIP benchmark" if index == "sensex" else "Nifty 50 SIP benchmark",
                "matched_to": ladder["name"],
                "capital": bench_sim["capital"],
                "final_value": bench_sim["value"],
                "xirr": bench_sim["xirr"] * 100.0,
                "max_dd": bench_sim["max_dd"] * 100.0,
                "avg_dd": bench_sim["avg_dd"] * 100.0,
                "underwater_pct": bench_sim["underwater_pct"],
                "sd": bench_risk["sd"],
                "downside": bench_risk["downside"],
                "sharpe": bench_risk["sharpe"],
                "sortino": bench_risk["sortino"],
                "calmar": bench_risk["calmar"],
                "per_week": per_week,
            }
        rows.append({
            "id": ladder["id"],
            "name": ladder["name"],
            "family": ladder["family"],
            "formula": ladder["formula"],
            "raw": ladder["raw"],
            "amounts": ladder["amounts"],
            "capital": sim["capital"],
            "final_value": sim["value"],
            "xirr": sim["xirr"] * 100.0,
            "benchmark_xirr": bench_sim["xirr"] * 100.0,
            "alpha": alpha,
            "edge_pct": (sim["value"] / bench_sim["value"] - 1.0) * 100.0 if bench_sim["value"] else None,
            "benchmark_per_week": per_week,
            "benchmark_value": bench_sim["value"],
            "benchmark_max_dd": bench_sim["max_dd"] * 100.0,
            "benchmark_avg_dd": bench_sim["avg_dd"] * 100.0,
            "benchmark_underwater_pct": bench_sim["underwater_pct"],
            "benchmark_sd": bench_risk["sd"],
            "benchmark_sharpe": bench_risk["sharpe"],
            "benchmark_sortino": bench_risk["sortino"],
            "benchmark_calmar": bench_risk["calmar"],
            "max_dd": sim["max_dd"] * 100.0,
            "avg_dd": sim["avg_dd"] * 100.0,
            "underwater_pct": sim["underwater_pct"],
            "dd_peak": sim["dd_peak"],
            "dd_trough": sim["dd_trough"],
            "beta": risk["beta"],
            "sd": risk["sd"],
            "downside": risk["downside"],
            "sharpe": risk["sharpe"],
            "sortino": risk["sortino"],
            "calmar": risk["calmar"],
        })

    rows.sort(key=lambda r: r["alpha"], reverse=True)
    reference["label"] = INDICES[index]["label"]
    for rank, row in enumerate(rows, 1):
        row["rank"] = rank

    out = {
        "index": index,
        "label": INDICES[index]["label"],
        "years": int(years),
        "variant": variant,
        "lump": bool(lump),
        "risk_free": rf,
        "start": dates[i0].isoformat(),
        "end": dates[i1].isoformat(),
        "trading_days": i1 - i0 + 1,
        "weekly_intervals": len(weeks),
        "crash_days": crash_days,
        "end_close": closes[i1],
        "level_counts": level_counts,
        "levels": ladder_book.LEVELS,
        "total_weight": ladder_book.TOTAL_WEIGHT,
        "ladders": rows,
        "benchmark": reference,
    }

    if ladder_id:
        chosen = next((l for l in ladder_book.LADDERS if l["id"] == ladder_id), None)
        if chosen is None:
            raise ValueError("unknown ladder: %s" % ladder_id)
        amounts = ladder_amounts(chosen, levels, crashes, week_end, variant, lump)
        sim = simulate(amounts, i0, i1, closes, dates)
        per_week = sim["capital"] / len(weeks)
        bench_sim = simulate(benchmark_amounts(weeks, per_week, n), i0, i1, closes, dates)
        step = max(1, (i1 - i0) // 240)
        labels, strat, bench = [], [], []
        for k, i in enumerate(range(i0, i1 + 1)):
            if k % step == 0 or i == i1:
                labels.append(dates[i].isoformat())
                strat.append(round(sim["ratios"][k], 4))
                bench.append(round(bench_sim["ratios"][k], 4))
        out["series"] = {
            "dates": labels,
            "strategy": strat,
            "benchmark": bench,
            "ladder_id": ladder_id,
            "benchmark_per_week": per_week,
        }
    return out


def main():
    import sys
    index = sys.argv[1] if len(sys.argv) > 1 else "sensex"
    years = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    result = run(index, years)
    print("%s %dy %s -> %s  (%d ladders)"
          % (result["label"], result["years"], result["start"], result["end"], len(result["ladders"])))
    print("%-4s %-34s %8s %8s %8s %8s %7s %7s %7s %7s"
          % ("rank", "ladder", "XIRR", "bench", "alpha", "maxDD", "beta", "sd", "sharpe", "calmar"))
    for row in result["ladders"]:
        print("%-4d %-34s %7.2f%% %7.2f%% %+7.2f %7.2f%% %7.3f %7.2f %7.3f %7.3f"
              % (row["rank"], row["name"][:34], row["xirr"], row["benchmark_xirr"], row["alpha"],
                 row["max_dd"], row["beta"], row["sd"], row["sharpe"], row["calmar"]))


if __name__ == "__main__":
    main()
