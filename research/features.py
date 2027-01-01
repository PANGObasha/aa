"""Group wallets by method and describe the market at each entry and exit.

python3 research/features.py            groups every wallet saved in research/data/
python3 research/features.py 0xADDR ... entry signals per wallet, and which ones the wallets share
"""
import json
import sys
from collections import defaultdict
from statistics import median

import numpy as np

from backtest import EPS, in_order, net_profit, notional, trips
from collect import DATA, MINUTE
from vet import crypto

DAY = 86_400_000
WARMUP = 2 * 1440  # minutes of history a state needs


def load(addr):
    return in_order([f for n in ("fills", "twap_fills") for f in crypto(json.loads((DATA / addr / f"{n}.json").read_text()))])


def journal(fills):
    """Finished trips: entry, exit, adds after the first minute, adds made underwater, net pnl, peak size in USD."""
    book, done = {}, []
    for f, closing, old, opening, new in trips(fills):
        px, size = float(f["px"]), float(f["sz"])
        for key, part in ((old, closing), (new, opening)):
            if not key or part <= EPS or not key[2]:
                continue
            t = book.setdefault(key, {"coin": key[0], "side": key[1], "open": key[2], "open_px": px, "adds": 0, "under": 0,
                                      "pnl": 0.0, "pos": 0.0, "cost": px, "size": 0.0, "maker_entry": not f["crossed"]})
            t["pnl"] += net_profit(f) * part / size
            if key is new and part is opening:
                if t["pos"] and f["time"] - t["open"] > MINUTE:
                    t["adds"] += 1
                    t["under"] += (px - t["cost"]) * t["side"] < 0
                t["cost"] = (t["cost"] * t["pos"] + px * part) / (t["pos"] + part)
                t["pos"] += part
                t["size"] = max(t["size"], t["pos"] * px)
            else:
                t["pos"] -= part
                if t["pos"] <= t["size"] / px * 1e-6:
                    t["close"], t["close_px"] = f["time"], px
                    done.append(book.pop(key))
    return done


def classify(j, volume):
    """Method group. Cross-exchange arbitrage cannot be seen from one exchange: very fast, thin-margin trading stands in."""
    days = max((j[-1]["close"] - j[0]["open"]) / DAY, 1)
    hold = median(t["close"] - t["open"] for t in j) / MINUTE
    adds = sum(t["adds"] for t in j)
    if len(j) / days > 20 and (hold < 3 or sum(t["pnl"] for t in j) / volume < 3e-4):
        return "arb/mm"
    if adds >= len(j) and sum(t["under"] for t in j) / adds > 0.6:
        return "dca"
    return "fast" if len(j) / days >= 0.5 and hold <= 8 * 60 else "slow"


def styles(j, fills, z_long, z_short, funding_usd):
    """Every method the numbers support; a wallet can have several. Thresholds are judgement calls, not fitted."""
    wins, losses = [t["pnl"] for t in j if t["pnl"] > 0], [-t["pnl"] for t in j if t["pnl"] <= 0]
    payoff = np.mean(wins) / max(np.mean(losses), 1e-9) if wins and losses else 0
    net = sum(t["pnl"] for t in j)
    hold = median(t["close"] - t["open"] for t in j) / MINUTE
    adds = sum(t["adds"] for t in j)
    under = sum(t["under"] for t in j) / max(adds, 1)
    spans = sorted((t["open"], t["close"], t["side"]) for t in j)
    # share of trips opened while a trip on the other side was running
    hedged = np.mean([any(a <= o < b and s != side for a, b, s in spans[max(0, i - 50):i])
                      for i, (o, _, side) in enumerate(spans)])
    victims = sum(notional(f) for f in fills if "liquidation" in f and not f["crossed"])

    def lean(name):  # > 0: trades with the move, < 0: against it
        a, b = z_long.get(name, (0, 0.5, 0)), z_short.get(name, (0, 0.5, 0))
        return (a[0] * a[2] ** 0.5 - b[0] * b[2] ** 0.5) / max(a[2] + b[2], 1) ** 0.5

    short, day = lean("ret_60m"), lean("ret_1440m")
    wild = max(z_long.get("volatility_1h", (0,))[0], z_short.get("volatility_1h", (0,))[0])
    tests = {
        "mean reversion": short <= -4,
        "momentum/breakout": short >= 4,
        "trend following": day >= 4 and hold > 8 * 60,
        "trades volatility bursts": wild >= 6,
        "averages down": adds >= len(j) * 0.5 and under > 0.6,
        "pyramids winners": adds >= len(j) * 0.5 and under < 0.4,
        "scaling in, many clips": adds >= len(j) * 10,
        "catches liquidations": victims > 0.03 * sum(map(notional, fills)),
        "many small losses, few big wins": len(wins) / len(j) < 0.45 and payoff > 1.5,
        "many small wins, rare big losses": len(wins) / len(j) > 0.65 and payoff < 1,
        "long/short hedged": hedged > 0.4,
        "earns funding": funding_usd > 0.2 * abs(net),
        "scalping": hold < 60, "intraday": 60 <= hold < 1440, "swing": hold >= 1440,
    }
    return [k for k, v in tests.items() if v]


def off_market(fills, markets):
    """Share of notional filled more than 1% outside OKX's range that minute; None if nothing overlaps.

    High means pre-arranged or thin-book trades nobody else could get (0x8bae, claims/015).
    """
    total = outside = 0.0
    for f in fills:
        m = markets.get(f["coin"])
        i = (f["time"] - m.first) // MINUTE if m else -1
        if 0 <= i < m.n:
            total += notional(f)
            if not m.low[i] * 0.99 <= float(f["px"]) <= m.high[i] * 1.01:
                outside += notional(f)
    return outside / total if total else None


def rsi(close, n=14):
    """Wilder RSI."""
    move = np.diff(close, prepend=close[0])
    up, down = np.maximum(move, 0), np.maximum(-move, 0)
    out, u, d = np.full(len(close), 50.0), 0.0, 0.0
    for i in range(1, len(close)):
        u, d = u + (up[i] - u) / n, d + (down[i] - d) / n
        out[i] = 100 * u / (u + d) if u + d else 50.0
    return out


class Market:
    """Column i describes what was known when minute i began: candles up to i - 1 only."""

    def __init__(self, rows):
        self.first = int(rows[0][0])
        _, _, high, low, close, vol = np.array([[float(x) for x in r[:6]] for r in rows]).T
        n = len(close)
        log = np.log(close)
        c = {}
        for k in (5, 60, 240, 1440):
            c[f"ret_{k}m"] = np.concatenate([np.zeros(k), log[k:] - log[:-k]])
        for k in (1, 5, 15, 60):
            bars = rsi(close[k - 1::k])
            c[f"rsi_{k}m"] = np.concatenate([np.full(k - 1, 50.0), np.repeat(bars, k)])[:n]
        mean = lambda x, k: np.concatenate([np.full(k - 1, np.nan), np.convolve(x, np.ones(k) / k, "valid")])
        step = np.abs(np.diff(log, prepend=log[0]))
        for k in (60, 1440):
            c[f"above_mean_{k}m"] = log - mean(log, k)
        c["volatility_1h"] = mean(step, 60) / (mean(step, 1440) + 1e-12)
        c["volume_15m"] = mean(vol, 15) / (mean(vol, 1440) + 1e-12)
        window = np.lib.stride_tricks.sliding_window_view
        hi, lo = (np.concatenate([np.full(1439, np.nan), f(window(x, 1440), axis=1)]) for f, x in ((np.max, high), (np.min, low)))
        c["day_range_place"] = (close - lo) / (hi - lo + 1e-12)
        self.cols = {k: np.concatenate([[np.nan], v[:-1]]) for k, v in c.items()}
        self.n, self.high, self.low = n, high, low

    def index(self, t):
        i = (t - self.first) // MINUTE
        return int(i) if WARMUP <= i < self.n else None

    def state(self, t):
        i = self.index(t)
        return None if i is None else {k: float(v[i]) for k, v in self.cols.items()}


def signals(points, markets, seed=0, near=3 * 1440, draws=200):
    """feature -> (z, mean percentile, n). Each point is ranked against random minutes within 3 days in the same coin.

    0.5 means no different from a random time. Points at the same moment are not independent, so treat |z| < 4 as noise.
    """
    rng, ranks = np.random.default_rng(seed), defaultdict(list)
    for coin, t in points:
        m = markets.get(coin)
        i = m.index(t) if m else None
        if i is None:
            continue
        other = rng.integers(max(WARMUP, i - near), min(m.n, i + near), draws)
        sources = [("", m)] + ([("btc_", markets["BTC"])] if coin != "BTC" and "BTC" in markets else [])
        for prefix, src in sources:
            shift = (m.first - src.first) // MINUTE
            at, pool = i + shift, other + shift
            if not 0 <= at < src.n or pool.min() < 0 or pool.max() >= src.n:
                continue
            for k, v in src.cols.items():
                x = v[pool]
                ranks[prefix + k].append(np.mean(x < v[at]) + np.mean(x == v[at]) / 2)
    return {k: (float((np.mean(r) - 0.5) * np.sqrt(12 * len(r))), float(np.mean(r)), len(r)) for k, r in ranks.items()}


def markets(coins):
    found = {}
    for c in sorted(set(coins) | {"BTC"}):
        path = DATA / "okx" / f"{c}.json"
        if path.exists():
            found[c] = Market(json.loads(path.read_text()))
    return found


def main(addrs):
    if not addrs:
        for d in sorted(p.parent for p in DATA.glob("0x*/funding.json"))  # fully collected wallets only:
            fills = load(d.name)
            j = journal(fills)
            if len(j) < 5:
                print(d.name, "too few crypto trips", len(j))
                continue
            days = max((j[-1]["close"] - j[0]["open"]) / DAY, 1)
            adds = sum(t["adds"] for t in j)
            print(f"{d.name} {classify(j, sum(map(notional, fills))):7} trips={len(j)} per_day={len(j) / days:.1f} "
                  f"hold={median(t['close'] - t['open'] for t in j) / MINUTE:.0f}m long={np.mean([t['side'] > 0 for t in j]):.0%} "
                  f"win={np.mean([t['pnl'] > 0 for t in j]):.0%} adds/trip={adds / len(j):.1f} "
                  f"underwater={sum(t['under'] for t in j) / max(adds, 1):.0%} maker_entry={np.mean([t['maker_entry'] for t in j]):.0%} "
                  f"net={sum(t['pnl'] for t in j):,.0f}")
            m = markets({t["coin"] for t in j})
            z = [signals([(t["coin"], t["open"]) for t in j if t["side"] == side], m) for side in (1, -1)]
            since = j[0]["open"]
            funding = sum(float(x["delta"]["usdc"]) for x in json.loads((d / "funding.json").read_text())
                          if x["time"] >= since and ":" not in x["delta"]["coin"])
            print("   ", ", ".join(styles(j, fills, *z, funding)), f"(funding {funding:,.0f})", "off-market:", off_market(fills, m), flush=True)
        return
    js = {a: journal(load(a)) for a in addrs}
    m = markets({t["coin"] for j in js.values() for t in j})
    for side, name in ((1, "LONG"), (-1, "SHORT")):
        z = {a: signals([(t["coin"], t["open"]) for t in j if t["side"] == side], m) for a, j in js.items()}
        print(name, "entries; z and (mean percentile)")
        for k in sorted({k for v in z.values() for k in v}):
            row = [z[a].get(k, (0, 0.5, 0)) for a in addrs]
            strong = [np.sign(r[0]) for r in row if abs(r[0]) >= 4]
            shared = "  SHARED" if len(strong) >= 2 and len(set(strong)) == 1 else ""
            print(f"  {k:22}", " ".join(f"{r[0]:6.1f} ({r[1]:.2f}, n={r[2]})" for r in row), shared)


if __name__ == "__main__":
    main(sys.argv[1:])
