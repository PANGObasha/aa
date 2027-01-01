"""Consistency and risk numbers from Hyperliquid portfolio history."""
from statistics import median

DAY_MS = 86_400_000
RECENT_DAYS = 180
MIN_BASE = 100 # USD; smaller intervals give meaningless returns


def stats(account_history, pnl_history):
    """Inputs are API [ms, "value"] pairs. Returns None if nothing is measurable.

    shortcut: allTime history is sampled about every 2 weeks, so drawdown is a
    lower bound; use recorded fills when it has to be exact.
    """
    av = [float(v) for _, v in account_history]
    pnl = [float(v) for _, v in pnl_history]
    times = [t for t, _ in pnl_history]
    index = peak = 1.0
    max_dd = covered = recent_covered = 0.0
    recent = 1.0
    months = {}
    for i in range(1, min(len(av), len(pnl))):
        gain = pnl[i] - pnl[i - 1]
        base = max(av[i - 1], av[i] - gain)  # av[i] - gain = start plus deposits
        if base < MIN_BASE:
            continue
        growth = max(1 + gain / base, 0)
        days = (times[i] - times[i - 1]) / DAY_MS
        index *= growth
        peak = max(peak, index)
        max_dd = max(max_dd, 1 - index / peak)
        covered += days
        if times[i - 1] >= times[-1] - RECENT_DAYS * DAY_MS:
            recent *= growth
            recent_covered += days
        month = int((times[i] - times[0] - 1) // (30 * DAY_MS))
        months[month] = months.get(month, 0) + gain
    if not covered:
        return None
    total = sum(months.values())
    return {
        "days": round(covered),
        "monthly": index ** (30.44 / covered) - 1,
        "recent_monthly": recent ** (30.44 / recent_covered) - 1 if recent_covered else 0.0,
        "max_dd": max_dd,
        "top_month_share": max(months.values()) / total if total > 0 else 1.0,
        "total_pnl": total,
    }


def passes(s):
    return bool(s and s["days"] >= 180 and s["total_pnl"] > 0 and s["monthly"] >= 0.01
                and s["recent_monthly"] >= 0.01  # an edge that died a year ago is no use
                and s["max_dd"] <= 0.30 and s["top_month_share"] <= 0.5)


def median_hold_s(fills):
    """Median seconds from opening a position to closing or flipping it."""
    opened, held = {}, []
    for f in sorted(reversed(fills), key=lambda f: f["time"]):
        start = float(f["startPosition"])
        end = start + float(f["sz"]) * (1 if f["side"] == "B" else -1)
        coin = f["coin"]
        if abs(start) < 1e-9:
            opened[coin] = f["time"]
        elif abs(end) < 1e-9 or start * end < 0:
            if coin in opened:
                held.append((f["time"] - opened.pop(coin)) / 1000)
            if abs(end) >= 1e-9:
                opened[coin] = f["time"]
    return median(held) if held else None
