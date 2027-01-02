"""Our own copy of Cold Process's rule from claims 050 and 051, on OKX 15m candles: python3 research/cold.py

One coin at a time. While flat, at each 15m close: of the most traded coins take the one with the widest recent
range; if it is not far above its moving averages, buy at the next open. Then a martingale ladder below the
average price, a small target above it, and a loss cut when the ladder is full. Only simulates, no orders.
"""
import sys

import numpy as np

from backtest import MAKER_FEE, TAKER_FEE
from collect import DATA

BAR = 900_000
END = 1_793_577_600_000  # 2026-11-02: the holdout starts here
RULE = {
    # choice of coin
    "top": 15, "volume_min": 1440, "range_min": 180, "gate": 0.0195, "low_min": (180, 275, 420), "age_bars": 20 * 96,
    # sizes, as shares of the balance
    "first": 0.0121, "add": 1.33, "cap": 1.248,
    # the next buy sits this far below the average; the target this far above it
    "gap": 0.0142, "gap_range": 0.555, "gap_size": 0.0763, "range_hours": 450, "target": 0.01352, "target_size": 0.0071,
    "cut": True, "cut_share": 0.527 / 1.248, "cut_min": 480, "cut_above": 0.02,
    # costs; funding is paid per bar on the position
    "through": 0.0, "slip": 2e-4, "maker": MAKER_FEE, "taker": TAKER_FEE, "funding": 0.0, "margin": 0.02,
}


def ema(x, alpha, forget=96):
    """Along time for every coin at once. Short holes are skipped; after `forget` empty bars it starts again."""
    out, e, hole = np.full(x.shape, np.nan), np.full(len(x), np.nan), np.zeros(len(x), int)
    for i in range(x.shape[1]):
        v = x[:, i]
        empty = np.isnan(v)
        hole = np.where(empty, hole + 1, 0)
        e = np.where(empty | np.isnan(e), np.where(np.isnan(e), v, e), e + alpha * (v - e))
        e[hole > forget] = np.nan
        out[:, i] = np.where(empty, np.nan, e)
    return out


def per_bar(minutes):
    return 1 - (1 - 2 / (minutes + 1)) ** 15


def prepare(bars, p=RULE):
    """bars: coin -> rows [ms, open, high, low, close, quote volume]. Column i of each signal knows bar i and nothing later."""
    coins = sorted(bars)
    t0 = int(min(b[0, 0] for b in bars.values())) // (4 * BAR) * 4 * BAR
    n = (int(max(b[-1, 0] for b in bars.values())) - t0) // BAR // 4 * 4 + 4
    o, h, l, c, v = x = np.full((5, len(coins), n), np.nan)
    for k, coin in enumerate(coins):
        x[:, k, ((bars[coin][:, 0] - t0) // BAR).astype(int)] = bars[coin][:, 1:6].T
    age, run, hole = np.zeros(c.shape, np.int32), np.zeros(len(coins), int), np.zeros(len(coins), int)
    for i in range(n):
        empty = np.isnan(c[:, i])
        hole = np.where(empty, hole + 1, 0)
        run = np.where(hole > 96, 0, run + 1)
        age[:, i] = np.where(empty, 0, run)
    low = np.minimum.reduce([ema(c, per_bar(m)) for m in p["low_min"]])
    volume = np.where(age >= p["age_bars"], np.nan_to_num(ema(v, per_bar(p["volume_min"]))), 0)
    spread = np.nan_to_num(ema(np.log(h / l), per_bar(p["range_min"])))
    liquid = (np.argsort(np.argsort(-volume, 0, "stable"), 0) < p["top"]) & (volume > 0)
    hours = np.fmax.reduceat(h, np.arange(0, n, 4), 1), np.fmin.reduceat(l, np.arange(0, n, 4), 1)
    hourly = ema(np.log(hours[0] / hours[1]), 2 / (p["range_hours"] + 1), 24)
    # the ladder inside an hour uses the range up to the end of the hour before
    reach = np.repeat(np.concatenate([np.full((len(coins), 1), np.nan), hourly[:, :-1]], 1), 4, 1)
    return {"coins": coins, "t0": t0, "o": o, "h": h, "l": l, "c": c, "liquid": liquid, "limit": low * (1 + p["gate"]),
            "best": np.where(liquid, spread, -1).argmax(0), "reach": reach, "exit_ema": ema(c, per_bar(p["cut_min"]))}


def trip(m, k, i, end, p=RULE):
    """Buy coin k at the open of bar i. Returns (first bar, last bar, coin, net, biggest position, worst, buys, cuts, why).

    Everything is a share of the balance at the start. Inside a bar the low comes first: a bar that buys cannot sell.
    """
    o, h, l, c, reach, exit_ema = (m[x][k] for x in ("o", "h", "l", "c", "reach", "exit_ema"))
    scale = p["first"] / RULE["first"]  # a bigger first order keeps the same steps, as in claim 051
    cost = biggest = p["first"]
    size = cost / (o[i] * (1 + p["slip"]))
    done, worst, buys, cuts, last, j = -cost * p["taker"], 0.0, 0, 0, i, i

    def out(why, net):
        return i, j, k, net, biggest, worst, buys, cuts, why

    while True:
        if c[j] == c[j]:
            last, bought = j, False
            while cost < p["cap"] * 0.999:
                gap = p["gap"] + p["gap_range"] * reach[j] + p["gap_size"] * cost / scale
                price = min(cost / size * (1 - gap), o[j])
                if not l[j] < price * (1 - p["through"]):
                    break
                spend = min(p["add"] * size * price, p["cap"] - cost)
                size, cost, done = size + spend / price, cost + spend, done - spend * p["maker"]
                buys, bought = buys + 1, True
            done -= size * c[j] * p["funding"]
            biggest, worst = max(biggest, cost), min(worst, done + size * l[j] - cost)
            if 1 + done + size * l[j] - cost <= p["margin"] * size * l[j]:
                worst = -1.0
                return out("liquidated", -1.0)
            if j > i and not bought:
                price = cost / size * (1 + p["target"] - p["target_size"] * cost / scale)
                if h[j] > price * (1 + p["through"]):
                    return out("target", done + size * max(price, o[j]) * (1 - p["maker"]) - cost)
                if p["cut"] and cost > 0.95 * p["cap"] and c[j] >= exit_ema[j] * (1 + p["cut_above"]):
                    part = p["cut_share"]
                    done += part * (size * c[j] * (1 - p["taker"] - p["slip"]) - cost)
                    size, cost, cuts = size * (1 - part), cost * (1 - part), cuts + 1
        if j + 1 >= end or j - last >= 96:
            why = "end" if j + 1 >= end else "no candles"
            return out(why, done + size * c[last] * (1 - p["taker"] - p["slip"]) - cost)
        j += 1


def simulate(m, p=RULE, start=0, end=None, rng=None):
    """rng: pick a random liquid coin under its gate instead of the widest range. Returns trips, growth, drawdown to the lows."""
    end, i, equity, peak, fall, trips = end or m["c"].shape[1], start, 1.0, 1.0, 0.0, []
    while i < end - 1:
        open_ = m["o"][:, i + 1]
        ready = m["liquid"][:, i] & (m["c"][:, i] <= m["limit"][:, i]) & (open_ <= m["limit"][:, i]) & (m["reach"][:, i + 1] > 0)
        if rng is None:
            k = m["best"][i]
            ready = ready[k]
        elif ready.any():
            k = rng.choice(np.flatnonzero(ready))
        if not np.any(ready):
            i += 1
            continue
        t = trip(m, k, i + 1, end, p)
        trips.append(t)
        fall = max(fall, 1 - equity * (1 + t[5]) / peak)
        equity *= 1 + t[3]
        peak = max(peak, equity)
        i = t[1]
        if equity <= 0:
            break
    return trips, equity - 1, fall


def load(folder=DATA / "okx_15m_long"):
    bars = {f.stem: np.load(f) for f in sorted(folder.glob("*.npy"))}
    return {c: b[b[:, 0] < END] for c, b in bars.items()}


if __name__ == "__main__":
    m = prepare(load())
    years = [int((np.datetime64(f"{y}-01-01", "ms").astype(int) - m["t0"]) // BAR) for y in range(2022, 2027)] + [m["c"].shape[1]]
    account = {**RULE, "first": 0.02, "funding": 1e-4 / 32}  # 10 USD first order on 500 USD; 1 bp funding per 8 hours
    for cap in (126, 295, 1032):
        for cut in (True, False):
            for y, a, b in zip(range(2022, 2027), years, years[1:]):
                trips, growth, fall = simulate(m, {**account, "cap": cap / 500, "cut": cut}, a, b)
                worst = min(trips, key=lambda t: t[5])
                print(f"cap {cap} cut {cut} {y}: {growth:+.0%} drawdown {fall:.0%} trips {len(trips)} worst open {worst[5]:+.1%} {m['coins'][worst[2]]}"
                      f" longest {max(t[1] - t[0] for t in trips) / 96:.1f} days")
