from attribution import hourly, splits, walk
from backtest import MAKER_FEE, SLIPPAGE, TAKER_FEE, run, trips
from test_backtest import MIN, bars, fill, near

SPEC = {"X": {"lot": 0.01, "min_lots": 1}}
HOUR = 60 * MIN


def row(t, usdc, szi, samples=None):
    return {"time": t, "delta": {"coin": "X", "usdc": str(usdc), "szi": str(szi), "nSamples": samples}}


def paying(f, fee):
    return {**f, "fee": str(fee)}


# a flip closes one trip and opens another; a position from before the data has open time 0
parts = list(trips([fill(1, "A", 1, 3), fill(2, "A", 4, 2), fill(3, "B", 2, -2)]))
assert [(c, old, o, new) for _, c, old, o, new in parts] == [
    (1, ("X", 1, 0), 0, None),
    (2, ("X", 1, 0), 2, ("X", -1, 2 * MIN + 5_000)),
    (2, ("X", -1, 2 * MIN + 5_000), 0, None)]

# wallet buys at 100 and sells at 110 paying 0.1 each way; OKX only trades at 101 then 109, next opens 102 and 108
before = [fill(-5, "B", 1, 0), fill(-4, "A", 1, 1)]  # sets the median order to $100
trip = [*before, paying(fill(1, "B", 1, 0), 0.1), paying(fill(5, "A", 1, 1, px=110), 0.1)]
candles = {"X": bars((1, 101, 101, 101, 101), (2, 102, 102, 102, 102), (5, 109, 109, 109, 109),
                     (6, 108, 108, 108, 108))}
steps, runs = walk(trip, [], candles, SPEC, {})
change = dict(steps)
near(change["wallet"], 0.98)  # (10 - 0.2) * 0.1
near(change["okx_price"], -0.2)
near(change["delay"], -0.2)
near(change["slippage"], -0.1 * 210 * SLIPPAGE)
near(change["fees"], 0.02 - 0.1 * TAKER_FEE * (102 * (1 + SLIPPAGE) + 108 * (1 - SLIPPAGE)))
near(sum(change.values()), run(trip, candles, "maker", instruments=SPEC)["pnl"])
assert all(abs(change[k]) < 1e-9 for k in ("held_before", "copied_adds", "rounding", "funding"))

# a missed maker entry removes the whole trip, a missed exit costs the fallback
change = dict(walk(trip, [], {"X": bars(price=105)}, SPEC, {})[0])
near(change["missed_entries"], -(0.1 * (10 - 210 * MAKER_FEE) + change["exit_fallback"]))
assert change["exit_fallback"] < 0

# a position from before the window is the wallet's result, not ours
change = dict(walk([fill(1, "A", 1, 1, px=90)], [], {"X": bars()}, SPEC, {})[0])
near(change["wallet"], -change["held_before"])
near(change["wallet"], -10 * 10 / 90)

# one funding row covering several hours is spread over the hours the position was open
fills = [fill(0, "B", 1, 0), fill(90, "B", 2, 1), fill(150, "A", 3, 3)]
paid = hourly(fills, [row(0, -4, 2, 2)], {"X": bars(n=200)})
assert [t for t, _ in paid["X"]] == [HOUR, 2 * HOUR]
near(paid["X"][0][1] * 100, 1)  # $4 over 1 + 3 coins
near(paid["X"][1][1] * 100, 1)

# slices keep the number of trips and add up
rows = splits(trip, candles, runs)
for name in ("coin", "side", "hold", "entry"):
    assert sum(r["trips"] for r in rows if r["by"] == name) == 1
    near(sum(r["maker"] for r in rows if r["by"] == name), runs["maker"]["pnl"])
print("ok")
