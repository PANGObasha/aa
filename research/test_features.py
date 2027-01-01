import numpy as np

from features import Market, classify, journal, off_market, rsi, signals, styles

M = 60_000


def f(t, side, sz, px, start, pnl=0, crossed=True):
    return {"coin": "BTC", "time": t * M, "side": side, "sz": str(sz), "px": str(px), "startPosition": str(start),
            "closedPnl": str(pnl), "fee": "1", "feeToken": "USDC", "crossed": crossed, "oid": t, "tid": t}


# one long: open, add lower, close; fees come off the result
(t,) = journal([f(1, "B", 1, 100, 0, crossed=False), f(5, "B", 1, 90, 1), f(61, "A", 2, 100, 2, 10)])
assert (t["side"], t["open"], t["close"], t["pnl"]) == (1, 1 * M, 61 * M, 7)
assert t["adds"] == 1 and t["under"] == 1 and t["maker_entry"]

assert rsi(np.arange(1.0, 50))[-1] == 100 and rsi(np.arange(50.0, 1, -1))[-1] == 0

# the state at a time must not change when later candles change
px = 100 + np.cumsum(np.random.default_rng(1).normal(size=8000))
rows = [[str(i * M), str(p), str(p + 1), str(p - 1), str(p), "5"] for i, p in enumerate(px)]
cut = [r if i < 6000 else [r[0], "9", "9", "9", "9", "9"] for i, r in enumerate(rows)]
a, b = (Market(r).state(6000 * M + 30_000) for r in (rows, cut))
assert a == b and len(a) > 8 and all(np.isfinite(v) for v in a.values())
assert Market(rows).state(10 * M) is None  # not enough history

# entries placed right after every sharp drop show as low in their own market's distribution; random ones do not
m = Market(rows)
drop = m.cols["ret_60m"]
ok = np.arange(3000, 7900)
low = ok[np.argsort(drop[ok])[:60]]
z = signals([("BTC", i * M) for i in low], {"BTC": m}, seed=1)
assert z["ret_60m"][0] < -5
z = signals([("BTC", i * M) for i in np.random.default_rng(2).choice(ok, 60, replace=False)], {"BTC": m}, seed=1)
assert abs(z["ret_60m"][0]) < 3.5

day = 86_400_000


def trip(i, under, hold):
    return {"open": i * day // 4, "close": i * day // 4 + hold * M, "adds": 2, "under": under * 2, "pnl": 5, "size": 1000}


assert classify([trip(i, 0, 20) for i in range(200)], 1e6) == "fast"
assert classify([trip(i, 1, 20) for i in range(200)], 1e6) == "dca"
assert classify([trip(i * 8, 0, 3000) for i in range(40)], 1e6) == "slow"
assert classify([{**trip(i, 0, 1), "open": i * day // 50, "close": i * day // 50 + M} for i in range(5000)], 1e9) == "arb/mm"

base = [{**trip(i, 1, 20), "side": 1, "pnl": 1 if i % 5 else -2} for i in range(100)]
got = styles(base, [], {"ret_60m": (-9, 0.1, 100)}, {}, 0)
assert {"mean reversion", "averages down", "scalping", "many small wins, rare big losses"} <= set(got)
assert "momentum/breakout" not in got
# selling short after a rise is also mean reversion; buying after a rise is momentum
assert "mean reversion" in styles(base, [], {}, {"ret_60m": (9, 0.9, 100)}, 0)
assert "momentum/breakout" in styles(base, [], {"ret_60m": (9, 0.9, 100)}, {}, 0)
at = lambda scale: {"coin": "BTC", "time": 500 * M, "px": str(px[500] * scale), "sz": "1"}
assert off_market([at(1)], {"BTC": m}) == 0 and off_market([at(1.2)], {"BTC": m}) == 1
assert off_market([{**at(1), "coin": "ETH"}], {"BTC": m}) is None
print("ok")
