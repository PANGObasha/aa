"""python3 research/test_cold.py"""
import numpy as np

from cold import BAR, RULE, prepare, simulate, trip

P = {**RULE, "slip": 0.0, "maker": 0.0, "taker": 0.0}


def market(path, reach=0.01):
    """One coin from rows (open, high, low, close)."""
    x = np.array([path], float)
    o, h, l, c = x.transpose(2, 0, 1)
    return {"o": o, "h": h, "l": l, "c": c, "reach": np.full(o.shape, reach), "exit_ema": np.full(o.shape, 90.0)}


flat = (100, 100, 100, 100)
# target of the first order: 1.352% - 0.71% x position; a touch is not a fill
price = 100 * (1 + 0.01352 - 0.0071 * 0.0121)
t = trip(market([flat, (100, price, 100, 100), (100, price + 0.01, 100, 100)]), 0, 0, 3, P)
assert t[1] == 2 and t[8] == "target" and np.isclose(t[3], 0.0121 * (price / 100 - 1))
# the second buy is 1.33 x the size at the claimed distance; a bar that buys never sells
gap = 0.0142 + 0.555 * 0.01 + 0.0763 * 0.0121
t = trip(market([flat, (100, 200, 100 * (1 - gap) - 0.01, 100), flat]), 0, 0, 3, P)
assert t[6] == 1 and t[1] == 2 and np.isclose(t[4], 0.0121 * (1 + 1.33 * (1 - gap)))
# a collapse fills the ladder to the cap and liquidates only when the cap is above the account
crash = [flat, (100, 100, 1, 1), (1, 1, 1, 1)]
assert np.isclose(trip(market(crash), 0, 0, 3, P)[4], P["cap"]) and trip(market(crash), 0, 0, 3, P)[8] == "liquidated"
t = trip(market(crash), 0, 0, 3, {**P, "first": 0.02, "cap": 0.252})
assert -0.252 < t[3] < -0.2
# no look-ahead: changing the future does not change past signals or finished trips
rng = np.random.default_rng(0)


def coin(seed_scale):
    c = 100 * np.exp(np.cumsum(rng.normal(0, seed_scale, 4000)))
    o = np.r_[100, c[:-1]]
    return np.c_[np.arange(4000) * BAR, o, np.maximum(o, c) * 1.001, np.minimum(o, c) * 0.999, c, rng.uniform(1, 2, 4000)]


bars = {k: coin(s) for k, s in {"A": 0.003, "B": 0.004, "C": 0.002}.items()}
cutoff = 3000
later = {k: np.r_[b[:cutoff], np.c_[b[cutoff:, 0], b[cutoff:, 1:] * 3]] for k, b in bars.items()}
one, two = prepare(bars), prepare(later)
for key in ("best", "limit", "liquid", "exit_ema"):
    assert np.array_equal(one[key][..., :cutoff], two[key][..., :cutoff], equal_nan=key != "liquid"), key
assert np.array_equal(one["reach"][:, :cutoff], two["reach"][:, :cutoff], equal_nan=True)
a, b = (sorted(t for t in simulate(m)[0] if t[1] < cutoff - 1) for m in (one, two))
assert a == b and len(a) > 10
print("ok")
