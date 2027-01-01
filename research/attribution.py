"""Walk a wallet's own result to our OKX replay, one change at a time: python3 research/attribution.py 0xADDR ..."""
import json
import random
import sys
from bisect import bisect_right
from collections import defaultdict
from statistics import median

from backtest import (
    MAKER_FEE,
    MINUTE,
    TAKER_FEE,
    at_market,
    bounds,
    maker,
    market,
    run,
    signed,
    table,
    taker,
    trips,
    wallet_pnl,
)
from collect import DATA

HOUR = 60 * MINUTE
HOLDS = ((5, "<5m"), (60, "5-60m"), (1440, "1-24h"), (float("inf"), ">24h"))


def copied(price, slippage=False, taker_fee=False):
    """Fill rule: price is "wallet", "okx" (nearest price OKX traded in that minute) or a delay in minutes."""
    def rule(o, t, bar):
        if o.last:
            px, fee = bar[3], 0.0
        else:
            if isinstance(price, int):
                if t < o.time + price * MINUTE:
                    return None
                px = bar[0]
            else:
                px = o.px if price == "wallet" else min(max(o.px, bar[2]), bar[1])
            fee = o.wallet_rate * o.px / px  # the wallet's fee per coin, so price steps do not move the fee
        if slippage:
            slipped = at_market(o, px)[0]
            px, fee = slipped, fee * px / slipped
        return px, TAKER_FEE if taker_fee else fee
    return rule


def at_limit(o, t, bar):
    """Every limit order fills at its own price."""
    if o.last:
        return at_market(o, bar[3])
    return (o.px, MAKER_FEE) if t > o.time else None


def missing_exits(o, t, bar):
    return (at_limit if o.entry else maker)(o, t, bar)


def hourly(fills, rows, candles):
    """The wallet's funding as OKX-style rates. Old rows sum up to 24 hours starting at their timestamp."""
    start, end = bounds(candles)
    times, sizes = defaultdict(list), defaultdict(list)
    for f in sorted(fills, key=lambda f: f["time"]):
        times[f["coin"]].append(f["time"])
        sizes[f["coin"]].append(float(f["startPosition"]) + signed(f))

    def held(coin, t):
        i = bisect_right(times[coin], t)
        return sizes[coin][i - 1] if i else 0.0

    paid = defaultdict(list)
    for r in rows:
        d, coin = r["delta"], r["delta"]["coin"]
        if coin not in candles:
            continue
        if d["nSamples"]:
            hours = {t: held(coin, t) for t in range(r["time"], r["time"] + 24 * HOUR, HOUR)}
        else:
            hours = {r["time"]: float(d["szi"])}
        total = sum(hours.values())
        for t, size in hours.items():
            if abs(size) > 1e-9 and abs(total) > 1e-9 and start <= t < end + MINUTE:
                first, opens = candles[coin][:2]
                paid[coin].append((t, -float(d["usdc"]) / total / opens[(t - first) // MINUTE]))
    return paid


def walk(fills, rows, candles, instruments, funding):
    """[(step, change in $)] from 0 to our maker result, and the runs by name."""
    own = hourly(fills, rows, candles)
    fine = {c: {"lot": i["lot"] / 1e6, "min_lots": 1} for c, i in instruments.items()}

    def go(rule, specs=instruments, rates=own):
        return run(fills, candles, rule, instruments=specs, funding=rates)

    runs = {
        "copied_adds": go(copied("wallet"), fine),
        "rounding": go(copied("wallet")),
        "okx_price": go(copied("okx")),
        "delay": go(copied(1)),
        "slippage": go(copied(1, slippage=True)),
        "fees": go(copied(1, slippage=True, taker_fee=True)),
        "funding": go(taker, rates=funding),
        "limit_fills": go(at_limit, rates=funding),
        "exit_fallback": go(missing_exits, rates=funding),
        "missed_entries": go(maker, rates=funding),
    }
    exact = runs["copied_adds"]
    wallet = wallet_pnl(fills, rows, candles) * exact["scale"]
    fresh = sum(v for trip, v in exact["by_trip"].items() if trip[2])
    steps, value = [("wallet", wallet), ("held_before", fresh - wallet)], fresh
    for name, r in runs.items():
        steps.append((name, r["pnl"] - value))
        value = r["pnl"]
    runs |= {"taker": runs["funding"], "maker": runs["missed_entries"]}
    assert abs(sum(change for _, change in steps) - runs["maker"]["pnl"]) < 1e-6
    for d in (5, 15):
        runs[f"delay_{d}"] = go(copied(d))
    return steps, runs


def trip_facts(fills, candles):
    """What the wallet did on each trip: holding minutes, share opened with maker orders, notional, PnL before funding."""
    start, end = bounds(candles)
    inside = [f for f in sorted(fills, key=lambda f: f["time"])
              if f["coin"] in candles and start <= f["time"] < end + MINUTE]
    facts = defaultdict(lambda: {"closed": end, "opened": 0.0, "maker": 0.0, "adds": set(), "pnl": 0.0, "size": 0.0})
    for f, closing, old, opening, new in trips(inside):
        px, fee, size = float(f["px"]), float(f["fee"]), float(f["sz"])
        if closing:
            t = facts[old]
            t["pnl"] += old[1] * closing * px - fee * closing / size
            t["size"] -= closing
            t["closed"] = f["time"] if t["size"] < 1e-9 else end
        if opening:
            t = facts[new]
            t["pnl"] -= new[1] * opening * px + fee * opening / size
            t["size"] += opening
            t["opened"] += opening * px
            t["maker"] += 0 if f["crossed"] else opening * px
            t["adds"].add(f.get("twapId") or f["oid"])
    for (coin, side, _), t in facts.items():
        if abs(t["size"]) > 1e-9:
            t["pnl"] += side * t["size"] * candles[coin][4][(end - candles[coin][0]) // MINUTE]
    return facts


def splits(fills, candles, runs):
    """Results by coin, side, holding time and entry type, for trips the wallet opened inside the window."""
    facts = trip_facts([{"crossed": True, **f} for f in fills], candles)
    scale = runs["maker"]["scale"]
    groups = defaultdict(list)
    for trip, t in facts.items():
        if not trip[2]:
            continue
        minutes = (t["closed"] - trip[2]) / MINUTE
        share = t["maker"] / t["opened"]
        for by, name in (("coin", trip[0]), ("side", "long" if trip[1] > 0 else "short"),
                         ("hold", next(label for top, label in HOLDS if minutes < top)),
                         ("entry", "maker" if share > 0.9 else "taker" if share < 0.1 else "mixed")):
            groups[by, name].append(trip)
    rows = []
    for (by, name), members in sorted(groups.items()):
        row = {"by": by, "name": name, "trips": len(members),
               "opened": sum(facts[t]["opened"] for t in members) * scale}
        for column, key in (("wallet", "copied_adds"), ("okx_price", "okx_price"), ("delay", "delay"),
                            ("taker", "taker"), ("maker", "maker")):
            row[column] = sum(runs[key]["by_trip"].get(t, 0.0) for t in members)
        rows.append(row)
    return rows


def interval(values):
    """90% bootstrap interval of the total; treats trips as independent, so it is too narrow if they cluster."""
    rng = random.Random(0)
    totals = sorted(sum(rng.choices(values, k=len(values))) for _ in range(2000))
    return totals[100], totals[1899]


def main(addrs):
    for addr in addrs:
        fills, twap, rows = (json.loads((DATA / addr / f"{n}.json").read_text())
                             for n in ("fills", "twap_fills", "funding"))
        fills += twap
        traded = {f["coin"] for f in fills if ":" not in f["coin"]}  # crypto only
        candles = {p.stem: table(json.loads(p.read_text())) for p in sorted((DATA / "okx").glob("*.json"))
                   if p.stem in traded}
        instruments, funding = market(candles, bounds(candles)[0])
        steps, runs = walk(fills, rows, candles, instruments, funding)
        facts = trip_facts(fills, candles)
        scale = runs["maker"]["scale"]

        # independent check: with the wallet's prices and fees the engine must return the wallet's own trips
        exact = run(fills, candles, copied("wallet"), funding=None,
                    instruments={c: {"lot": i["lot"] / 1e6, "min_lots": 1} for c, i in instruments.items()})
        worst = max(abs(t["pnl"] * scale - exact["by_trip"].get(k, 0.0)) for k, t in facts.items() if k[2])
        assert worst < 0.01, worst

        fresh = {k: t for k, t in facts.items() if k[2]}
        opened = sum(t["opened"] for t in fresh.values()) * scale
        print(f"\n{addr} trips {len(fresh)}, opened ${opened:.0f} at our size, scale 1/{1 / scale:.0f}, "
              f"median hold {median((t['closed'] - k[2]) / MINUTE for k, t in fresh.items()):.0f}m, "
              f"median orders per trip {median(len(t['adds']) for t in fresh.values())}, "
              f"maker share of entries {sum(t['maker'] for t in fresh.values()) * scale / opened:.2f}, "
              f"max leverage taker {runs['taker']['leverage']:.2f}, max_dd taker {runs['taker']['max_dd']:.3f} "
              f"maker {runs['maker']['max_dd']:.3f}, engine check ${worst:.4f}")
        value = 0
        for name, change in steps:
            value += change
            print(f"  {name:15}{change:10.2f}{value:10.2f}{change / opened * 1e4:9.1f} bps")
        print("  delay 0/1/5/15 min:", *(f"{runs[k]['pnl']:.2f}" for k in ("okx_price", "delay", "delay_5", "delay_15")))
        for key in ("copied_adds", "taker", "maker"):
            got = [runs[key]["by_trip"].get(k, 0.0) for k in fresh]
            top = sorted(got, reverse=True)
            print(f"  {key:12} total {sum(got):8.2f}  90% [{interval(got)[0]:.2f}, {interval(got)[1]:.2f}]"
                  f"  without best trip {sum(top[1:]):.2f}, best 3 {sum(top[3:]):.2f}"
                  f"  winning trips {sum(v > 0 for v in got) / len(got):.2f}")
        print(f"  {'':16}{'trips':>6}{'opened':>9}{'wallet':>9}{'okx_px':>9}{'delay':>9}{'taker':>9}{'maker':>9}")
        for r in splits(fills, candles, runs):
            print(f"  {r['by']:6}{r['name']:10}{r['trips']:6}{r['opened']:9.0f}" + "".join(
                f"{r[c]:9.2f}" for c in ("wallet", "okx_price", "delay", "taker", "maker")))


if __name__ == "__main__":
    main(sys.argv[1:])
