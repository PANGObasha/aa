from vet import crypto, replay, value_at


def f(t, side, sz, px, start, pnl=0, coin="BTC"):
    return {"coin": coin, "time": t, "side": side, "sz": str(sz), "px": str(px),
            "startPosition": str(start), "closedPnl": str(pnl), "fee": "0", "feeToken": "USDC", "tid": t}


# long 1 @100, add 1 @90 while losing, close both @100: one trip, +10, all adds underwater
r = replay([f(1, "B", 1, 100, 0), f(2, "B", 1, 90, 1), f(3, "A", 2, 100, 2, 10)])
assert r["trips"] == [10] and r["underwater_adds"] == 1.0
assert r["drop"] == 10 and r["drop_from"] == 1  # the unrealised loss at the second fill counts
assert value_at([[0, "5"], [10, "7"]], 8) == 7

# adding to a winner is not averaging down
r = replay([f(1, "B", 1, 100, 0), f(2, "B", 1, 110, 1), f(3, "A", 2, 120, 2, 30)])
assert r["underwater_adds"] == 0 and r["drop"] == 0

# short side is mirrored
r = replay([f(1, "A", 1, 100, 0), f(2, "A", 1, 110, -1), f(3, "B", 2, 105, -2, 0)])
assert r["underwater_adds"] == 1.0 and r["drop"] == 10

# a position opened before the history starts is not counted as a trip
assert replay([f(1, "A", 1, 100, 1, 50)])["trips"] == []

# a flip closes one trip and opens another
r = replay([f(1, "B", 1, 100, 0), f(2, "A", 2, 110, 1, 10), f(3, "B", 1, 100, -1, 10)])
assert r["trips"] == [10, 10]
assert [x["coin"] for x in crypto([f(1, "B", 1, 1, 0, coin=c) for c in ("BTC", "xyz:NVDA", "@107", "#21")])] == ["BTC"]
print("ok")
