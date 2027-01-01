"""Our copy of 0xb854's rules on OKX 15m candles: python3 research/bot.py [fetch]

At each 15m close, per coin (claims 020-023):
  arm   if the close fell and the slope of the last 23 closes is steep enough
  buy   limit at close - k_in * ATR, cancelled at the next close
  sell  everything at close + k_out * ATR, re-placed every close, from the bar after the buy
No real orders: this only simulates.
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from backtest import MAKER_FEE
from collect import DATA, okx

BAR = 900_000
#        k_in  k_out  slope (bps per bar)  size weight
RULES = {"BTC": (1.28, 0.40, -8.5, 1.0), "ETH": (1.01, 0.50, -8.05, 0.8), "SOL": (1.01, 0.50, -7.1, 0.9)}
SLOPE_BARS, ATR_BARS = 23, 12
CRASH_BARS, CRASH_SLOPE = 12, -17.9  # second trigger, claims/024


def atr(high, low, close):
    prev = np.concatenate([close[:1], close[:-1]])
    true = np.maximum(high, prev) - np.minimum(low, prev)
    out = np.empty(len(close))
    out[0] = true[0]
    for i in range(1, len(close)):
        out[i] = out[i - 1] + (true[i] - out[i - 1]) / ATR_BARS
    return out


def slope(close, n=SLOPE_BARS):
    """Least-squares slope of the last n closes in bps of the current close per bar."""
    x = np.arange(n) - (n - 1) / 2
    out = np.zeros(len(close))
    out[n - 1:] = np.lib.stride_tricks.sliding_window_view(close, n) @ x / (x @ x) / close[n - 1:] * 1e4
    return out


def crashed(close):
    """True while the steepest short slope of the last CRASH_BARS bars is a fast drop."""
    steep = slope(close, CRASH_BARS)
    padded = np.concatenate([np.zeros(CRASH_BARS - 1), steep])
    return np.lib.stride_tricks.sliding_window_view(padded, CRASH_BARS).min(1) <= CRASH_SLOPE


def simulate(bars, filtered=True, crash=False, per_coin=2, total=3, batch=0.0, through=0.0, fee=MAKER_FEE):
    """bars: coin -> array [ms, open, high, low, close] on one shared time grid.

    batch: BTC batch as a share of equity. through: how far past a limit price must trade to fill it.
    Returns trades [(open ms, close ms, coin, net return)], the equity curve and its worst value inside each bar.
    """
    plan = {}
    for coin, b in bars.items():
        k_in, k_out, steep, weight = RULES[coin]
        _, o, h, l, c = b.T
        a = atr(h, l, c)
        armed = (np.diff(c, prepend=c[0]) < 0) & ((slope(c) <= steep) | (crash & crashed(c)) if filtered else True)
        plan[coin] = o, h, l, c, c - k_in * a, c + k_out * a, armed, weight
    times = next(iter(bars.values()))[:, 0]
    lots, trades, cash = {c: [] for c in bars}, [], 1.0
    curve, lows = np.ones(len(times)), np.ones(len(times))
    for i in range(5 * SLOPE_BARS, len(times)):
        equity = curve[i - 1]
        # a slot freed by a sale counts from the next bar: the sale may come after this bar's low
        busy = sum(map(len, lots.values()))
        for coin, (o, h, l, c, buy, sell, armed, weight) in plan.items():
            keep = []
            ask, bid = sell[i - 1], buy[i - 1]
            held = lots[coin]
            if held and h[i] > ask * (1 + through):
                px = max(ask, o[i])
                for opened, paid, size in held:
                    net = px / paid * (1 - fee) - 1 - fee
                    cash += size * net
                    trades.append((opened, times[i], coin, net))
            else:
                keep = held
            if (armed[i - 1] and l[i] < bid * (1 - through) and len(held) < per_coin
                    and busy < total):
                busy += 1
                keep = keep + [(times[i], min(bid, o[i]), batch * weight * equity)]
            lots[coin] = keep

        def worth(column):
            return cash + sum(s * (plan[x][column][i] / p - 1) for x, ls in lots.items() for _, p, s in ls)

        curve[i], lows[i] = worth(3), worth(2)
    return trades, curve, lows


def drawdown(curve, lows):
    return float(np.max(1 - lows / np.maximum.accumulate(curve)))


def fetch(coin, since):
    def part(span):
        rows, after = [], span[1]
        while after > span[0]:
            time.sleep(0.5)
            got = okx(f"/market/history-candles?instId={coin}-USDT-SWAP&bar=15m&limit=300&after={after}")
            if not got:
                break
            rows += got
            after = int(got[-1][0])
        return rows

    end = int(time.time() * 1000) // BAR * BAR
    edges = np.linspace(since, end, 6).astype(int)
    with ThreadPoolExecutor(5) as pool:
        rows = {int(r[0]): [float(x) for x in r[:5]] for p in pool.map(part, zip(edges, edges[1:])) for r in p if r[8] == "1"}
    out = np.array([rows[t] for t in sorted(rows) if t >= since])
    (DATA / "okx_15m").mkdir(exist_ok=True)
    np.save(DATA / "okx_15m" / f"{coin}.npy", out)
    print(coin, len(out), time.strftime("%F", time.gmtime(out[0, 0] / 1e3)), "missing bars", int((out[-1, 0] - out[0, 0]) / BAR) + 1 - len(out), flush=True)


def load():
    raw = {c: np.load(DATA / "okx_15m" / f"{c}.npy") for c in RULES}
    shared = sorted(set.intersection(*(set(b[:, 0]) for b in raw.values())))
    return {c: b[np.isin(b[:, 0], shared)] for c, b in raw.items()}


def describe(trades):
    r = np.array([t[3] for t in trades]) * 1e4
    if not len(r):
        return "no trades"
    return f"n={len(r):5} avg={r.mean():6.1f}bps (+-{1.96 * r.std() / len(r) ** 0.5:4.1f}) win={np.mean(r > 0):.0%} worst={r.min():6.0f}"


if __name__ == "__main__":
    if sys.argv[1:] == ["fetch"]:
        import urllib.request
        opener = urllib.request.build_opener()
        opener.addheaders = [("User-Agent", "research-client/1.0")]  # OKX rejects urllib's default
        urllib.request.install_opener(opener)
        for c in RULES:
            fetch(c, 1_609_459_200_000)  # 2021-01-01
    else:
        HOLDOUT = 1_790_812_800_000  # 2026-10-01: left to Team B
        bars = {c: b[b[:, 0] < HOLDOUT] for c, b in load().items()}
        for name, kw in {"rule": {}, "rule, 2 bps through": {"through": 2e-4}, "rule + crash trigger, 2 bps through": {"through": 2e-4, "crash": True},
                         "no filter": {"filtered": False}}.items():
            trades, curve, lows = simulate(bars, batch=0.5, **kw)
            print(f"{name}: {describe(trades)} equity x{curve[-1]:.2f} max drawdown {drawdown(curve, lows):.0%}")
            for y in range(2021, 2027):
                part = [t for t in trades if time.gmtime(t[0] / 1e3).tm_year == y]
                at = np.array([time.gmtime(t / 1e3).tm_year == y for t in bars["BTC"][::96, 0]]).repeat(96)[:len(curve)]
                if at.any():
                    c, l = curve[at], lows[at]
                    print(f"  {y} {describe(part)} year {c[-1] / c[0] - 1:+.1%} dd {drawdown(c, l):.0%} ",
                          " ".join(f"{x}:{np.mean([t[3] for t in part if t[2] == x] or [0]) * 1e4:+.0f}" for x in RULES))
