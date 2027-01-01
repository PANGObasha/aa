from metrics import stats, passes, median_hold_s

DAY = 86_400_000


def hist(values, step=30):
    return [[i * step * DAY, str(v)] for i, v in enumerate(values)]


# steady 10% per 30 days for 8 months
pnl, av = [0], [1000]
for _ in range(8):
    gain = av[-1] * 0.10
    pnl.append(pnl[-1] + gain)
    av.append(av[-1] + gain)
s = stats(hist(av), hist(pnl))
assert s["days"] == 240 and abs(s["monthly"] - 0.1015) < 0.003 and s["max_dd"] == 0
assert passes(s)
assert passes({**s, "recent_monthly": 0.01}) and not passes({**s, "recent_monthly": 0.009})

# great old months then 8 flat ones: the lifetime average looks fine, recent does not
old = stats(hist([1000, 1300, 1700, 2200, 2900, 3800] + [3800] * 8),
            hist([0, 300, 700, 1200, 1900, 2800] + [2800] * 8))
assert old["monthly"] > 0.05 and old["recent_monthly"] == 0 and not passes(old)

# a deposit (account value jumps, pnl flat) is not a return
assert stats(hist([1000, 100_000]), hist([0, 0]))["monthly"] == 0

# a 50% loss shows as drawdown and fails
s = stats(hist([1000, 500, 600, 700, 800, 900, 1000, 1100]),
          hist([0, -500, -400, -300, -200, -100, 0, 100]))
assert abs(s["max_dd"] - 0.5) < 1e-9 and not passes(s)

# dust account intervals are skipped, not turned into huge returns
assert stats(hist([0, 0.5, 100]), hist([0, 50, 60])) is None


def fill(t, start, side):
    return {"coin": "BTC", "time": t * 1000, "startPosition": str(start), "sz": "1", "side": side}


# opened at 0s, closed at 600s; API order is newest first
assert median_hold_s([fill(600, 1, "A"), fill(0, 0, "B")]) == 600
assert median_hold_s([fill(0, 0, "B")]) is None
print("ok")
