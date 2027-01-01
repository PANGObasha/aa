from backtest import MAKER_FEE, SLIPPAGE, TAKER_FEE, in_order, run, table

MIN = 60_000
SPEC = {"lot": 0.01, "min_lots": 1}


def bars(*changes, n=30, price=100.0):
    """n flat minutes at price; each change is (minute, open, high, low, close)."""
    rows = [[i * MIN, price, price, price, price] for i in range(n)]
    for i, *ohlc in changes:
        rows[i][1:] = ohlc
    return table(rows)


def fill(minute, side, sz, start, px=100.0, coin="X", oid=None, pnl=0.0):
    return {"coin": coin, "time": minute * MIN + 5_000, "side": side, "sz": str(sz), "px": str(px),
            "startPosition": str(start), "oid": oid or (minute, side), "closedPnl": str(pnl), "fee": "0",
            "feeToken": "USDC"}


def go(fills, candles, mode, spec=SPEC, **kw):
    return run(fills, candles, mode, instruments=dict.fromkeys(candles, spec), **kw)


def near(a, b):
    assert abs(a - b) < 1e-9, (a, b)


# taker: next minute's open plus slippage and fee, both ways (base $10 at 100 = 0.1 coin)
trip = [fill(1, "B", 1, 0), fill(5, "A", 1, 1)]
r = go(trip, {"X": bars((2, 101, 101, 101, 101), (6, 110, 110, 110, 110))}, "taker")
buy, sell = 101 * (1 + SLIPPAGE), 110 * (1 - SLIPPAGE)
near(r["pnl"], 0.1 * (sell - buy - TAKER_FEE * (buy + sell)))

# maker: a touch is not a fill, trading through is, and the fill's own minute does not count
assert go(trip, {"X": bars((1, 100, 100, 90, 100))}, "maker")["trades"] == 0
r = go(trip, {"X": bars((2, 100, 100, 99.9, 100), (7, 100, 100.1, 100, 100))}, "maker")
assert r["trades"] == 2
near(r["pnl"], -0.1 * 200 * MAKER_FEE)

# the order lives exactly 10 minutes
hold = [fill(1, "B", 1, 0)]
assert go(hold, {"X": bars((11, 100, 100, 99, 100))}, "maker")["entry_fill_share"] == 1
assert go(hold, {"X": bars((12, 100, 100, 99, 100))}, "maker")["trades"] == 0

# missed exit falls back to taker at the open of minute 5 + 11
r = go(trip, {"X": bars((2, 100, 100, 99, 100), (16, 90, 90, 90, 90))}, "maker")
out = 90 * (1 - SLIPPAGE)
near(r["pnl"], 0.1 * (out - 100 - MAKER_FEE * 100 - TAKER_FEE * out))

# the wallet closes while our entry still rests: entry is cancelled, no phantom position
assert go(trip, {"X": bars((8, 100, 100, 90, 100))}, "maker")["trades"] == 0

# a position from before the window: its close is ignored and never opens a short
assert go([fill(1, "A", 1, 1)], {"X": bars()}, "taker")["trades"] == 0

# a flip closes the long and opens only the excess
r = go([fill(1, "B", 1, 0), fill(5, "A", 2, 1, oid=9), fill(8, "B", 1, -1, oid=10)], {"X": bars()}, "taker")
assert r["trades"] == 4 and r["left_open"] == 0 and abs(r["peak_gross"] - 10) < 1e-9

# below the minimum size: skipped, counted, and its close does nothing
r = go(trip, {"X": bars()}, "taker", spec={"lot": 0.01, "min_lots": 11})
assert (r["trades"], r["orders"], r["orders_below_min"]) == (0, 1, 1)

# partial fills of one order add up to a tradable size
parts = [fill(1, "B", 0.05, i * 0.05, oid=1) for i in range(20)]
r = go(parts, {"X": bars()}, "taker", spec={"lot": 0.05, "min_lots": 1})
assert r["trades"] == 3 and r["orders_below_min"] == 0  # two slices in, one close at the end
near(r["peak_gross"], 10)

# coins without OKX data: share of notional and profit
r = go(trip + [fill(3, "B", 6, 0, coin="Y", pnl=30)], {"X": bars()}, "taker")
near(r["skipped_share"], 6 / 8)
near(r["skipped_profit"], 30)

# base size comes from orders before the window when there are any (not from later ones)
r = go([fill(-5, "B", 2, 0), fill(-4, "A", 2, 2), *hold], {"X": bars()}, "taker")
near(r["peak_gross"], 5)

# longs pay positive funding, shorts receive it
funding = {"X": [(4 * MIN, 0.01)]}
near(go(hold, {"X": bars()}, "taker", funding=funding)["funding"], -0.1)
near(go([fill(1, "A", 1, 0)], {"X": bars()}, "taker", funding=funding)["funding"], 0.1)

# drawdown is measured on every minute's close, against capital
r = go(hold, {"X": bars((4, 50, 50, 50, 50))}, "taker")
assert 0.01 < r["max_dd"] < 0.0101
# one order filled in three parts within a millisecond arrives shuffled
parts = [{"coin": "X", "time": t, "startPosition": str(p), "side": side, "sz": "1"}
         for t, p, side in ((1, 0, "B"), (1, 1, "B"), (1, 2, "B"), (2, 3, "A"), (2, 2, "A"), (2, 1, "A"))]
assert in_order([parts[i] for i in (4, 2, 0, 3, 1, 5)]) == parts
print("ok")
