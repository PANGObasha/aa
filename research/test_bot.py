import numpy as np

from bot import BAR, CRASH_BARS, crashed, simulate, slope

assert abs(slope(np.linspace(100, 50, 60))[-1] / (-50 / 59 / 50 * 1e4) - 1) < 1e-9

# a steady slide, then a spike down that fills the bid, then a rebound that fills the offer
n = 200
close = 100 - 0.12 * np.arange(n)
bars = np.column_stack([np.arange(n) * BAR, close + 0.12, close + 0.15, close - 0.05, close])
bars[150, 3] = close[150] - 3
bars[151, 2] = close[150] + 3
trades, curve, lows = simulate({"BTC": bars.copy()}, batch=1.0)
assert [(t[0] // BAR, t[1] // BAR) for t in trades] == [(150, 151)] and trades[0][3] > 0
assert lows[150] < curve[150] and curve[-1] > 1
assert simulate({"BTC": bars}, batch=1.0, through=0.1)[0] == []

# the same spike in a flat market is not armed
flat = bars.copy()
flat[:, 1:] += (0.12 * np.arange(n))[:, None]
assert simulate({"BTC": flat}, batch=1.0)[0] == []

# nothing before bar 160 changes when later bars do
later = bars.copy()
later[160:, 1:] = 1
assert np.array_equal(simulate({"BTC": later}, batch=1.0)[1][:160], curve[:160])

# BTC sells and ETH dips in bar 151: with one slot in total ETH must not use the slot BTC frees in that bar
eth = np.column_stack([bars[:, 0], close + 0.12, close + 0.15, close - 0.05, close])
eth[151, 3] = close[151] - 3
eth[152, 2] = close[152] + 3  # so that an ETH buy would show up as a closed trade
both = {"BTC": bars, "ETH": eth}
assert "ETH" in [t[2] for t in simulate(both, batch=1.0, total=2)[0]]
assert "ETH" not in [t[2] for t in simulate(both, batch=1.0, total=1)[0]]
# a fast drop arms the second trigger from then on for a limited time, never before it
drop = np.full(100, 100.0)
drop[50:] = 94
hit = np.flatnonzero(crashed(drop))
assert hit[0] >= 50 and hit[-1] < 50 + 2 * CRASH_BARS
print("ok")
