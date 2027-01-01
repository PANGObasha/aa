"""Replay a wallet's fills on OKX 1m candles: python3 research/backtest.py 0xADDR ..."""
import json
import sys
import urllib.request
from array import array
from collections import Counter, defaultdict
from statistics import median
from types import SimpleNamespace

from collect import DATA, MINUTE, okx, okx_swap, save

# OKX regular-tier swap fees, from memory: confirm against the account's fee page before trusting results
REBATE = 0.5  # the user gets half of every OKX fee back
MAKER_FEE = 0.0002 * (1 - REBATE)
TAKER_FEE = 0.0005 * (1 - REBATE)
SLIPPAGE = 0.0002
REST_MINUTES = 10
MAX_LEVERAGE = 5
EPS = 1e-9


def table(rows):
    """Raw OKX rows, oldest first, as columns. Rows must be one minute apart."""
    first = int(rows[0][0])
    if any(int(r[0]) != first + i * MINUTE for i, r in enumerate(rows)):
        raise ValueError("gap in candles")
    return first, *(array("d", (float(r[c]) for r in rows)) for c in (1, 2, 3, 4))


def bounds(candles):
    """First and last minute covered by every coin."""
    return (max(t[0] for t in candles.values()),
            min(t[0] + (len(t[1]) - 1) * MINUTE for t in candles.values()))


def order_key(f):
    return f.get("twapId") or f["oid"]  # a TWAP is one order sent in many slices


def notional(f):
    return float(f["px"]) * float(f["sz"])


def net_profit(f):
    fee = float(f["fee"]) * (1 if f["feeToken"].startswith("USD") else float(f["px"]))  # spot fees are in the coin
    return float(f["closedPnl"]) - fee


def signed(f):
    return float(f["sz"]) * (1 if f["side"] == "B" else -1)


def median_order(fills):
    orders = Counter()
    for f in fills:
        if f["coin"][0] != "@" and "/" not in f["coin"]:  # perps only
            orders[order_key(f)] += notional(f)
    return median(orders.values()) if orders else None


def in_order(fills):
    """Time order. Fills in the same millisecond have random ids, so chain them by position: each starts where the last ended."""
    groups = defaultdict(list)
    for f in fills:
        groups[f["time"], f["coin"]].append(f)
    out, position = [], {}
    for (_, coin), rest in sorted(groups.items(), key=lambda g: g[0]):
        if coin not in position:  # first sight of the coin: start from the fill no other fill leads to
            ends = [float(f["startPosition"]) + signed(f) for f in rest]
            first = [f for f in rest if all(abs(float(f["startPosition"]) - e) > EPS for e in ends)]
            position[coin] = float((first or rest)[0]["startPosition"])
        while rest:
            f = min(rest, key=lambda f: abs(float(f["startPosition"]) - position[coin]))
            rest.remove(f)
            position[coin] = float(f["startPosition"]) + signed(f)
            out.append(f)
    return out


def trips(fills):
    """Yield (fill, closing size, trip closed, opening size, trip opened) for fills in time order.

    A trip is (coin, 1 long / -1 short, ms when it left flat); the time is 0 if it was open before these fills.
    """
    current = {}
    for f in fills:
        coin, before, change = f["coin"], float(f["startPosition"]), signed(f)
        old = new = None
        if abs(before) > EPS:
            old = current.get(coin) or (coin, 1 if before > 0 else -1, 0)
        closing = min(abs(before), abs(change)) if before * change < 0 else 0
        opening = abs(change) - closing
        if opening > EPS:
            new = old if old and not closing else (coin, 1 if change > 0 else -1, f["time"])
        else:
            opening = 0
        current[coin] = new or (old if closing < abs(before) - EPS else None)
        yield f, closing, old, opening, new


def at_market(o, px):
    return px * (1 + o.buy * SLIPPAGE), TAKER_FEE


# A fill rule gets an order, the minute and its (open, high, low, close), and returns (price, fee rate),
# None to keep waiting, or False to give up. o.last marks the forced close at the end of the window.
def taker(o, t, bar):
    if o.last:
        return at_market(o, bar[3])
    return at_market(o, bar[0]) if t > o.time else None


def maker(o, t, bar):
    if o.last:
        return at_market(o, bar[3])
    if t > o.time + REST_MINUTES * MINUTE:
        return False if o.entry else at_market(o, bar[0])
    if t > o.time and (bar[2] < o.px if o.buy == 1 else bar[1] > o.px):
        return o.px, MAKER_FEE
    return None


def run(fills, candles, mode, base_usd=10, capital=500, instruments=None, funding=None):
    """candles: {coin: table(rows)}, instruments: {coin: {lot (in coins), min_lots}}, funding: {coin: [(ms, rate)]}.

    mode is "taker", "maker" or a fill rule. Every trip has its own position (long and short can coexist, as in
    OKX hedge mode), so an exit can never open a position.
    """
    rule = {"taker": taker, "maker": maker}.get(mode, mode)
    start, end = bounds(candles)
    fills = in_order(fills)
    window = [f for f in fills if start <= f["time"] < end + MINUTE]
    # sizing may only use orders known before the window; without any, it falls back to all orders (look-ahead)
    scale = base_usd / (median_order([f for f in fills if f["time"] < start]) or median_order(fills))

    by_minute = defaultdict(list)
    for part in trips(f for f in window if f["coin"] in candles):
        by_minute[part[0]["time"] // MINUTE * MINUTE].append(part)
    rates = defaultdict(list)
    for coin, rows in (funding or {}).items():
        for t, rate in rows:
            rates[t // MINUTE * MINUTE].append((coin, rate))

    pos = {}  # trip -> lots held
    resting = []  # orders waiting for a fill
    carry = Counter()  # (order, coin, side) -> part of a wallet order still below one tradable size
    owed = Counter()  # trip -> lots to exit, still below one tradable size
    opened = {}  # opening orders: key -> did we send anything
    by_trip = Counter()
    s = Counter()
    equity = peak = low = cash = float(capital)

    def bar(coin, t):
        first, *columns = candles[coin]
        return [c[(t - first) // MINUTE] for c in columns]

    def execute(o, t):
        """True when the order is finished."""
        nonlocal cash
        filled = rule(o, t, bar(o.trip[0], t))
        if filled is None:
            return False
        if filled:
            px, rate = filled
            value = o.lots * instruments[o.trip[0]]["lot"] * px
            pos[o.trip] = pos.get(o.trip, 0) + (o.lots if o.entry else -o.lots)
            if not pos[o.trip]:
                del pos[o.trip]
            cash -= o.buy * value + rate * value
            by_trip[o.trip] -= o.buy * value + rate * value
            s["fees"] += rate * value
            s["trades"] += 1
            s["entered"] += value if o.entry else 0
            s["exit_fallbacks"] += rule is maker and not (o.entry or o.last) and t > o.time + REST_MINUTES * MINUTE
        return True

    def send(f, trip, lots, entry, t):
        o = SimpleNamespace(trip=trip, lots=lots, entry=entry, buy=trip[1] if entry else -trip[1], px=float(f["px"]),
                            time=t, wallet_rate=float(f["fee"]) / notional(f), last=False)
        s["sent"] += lots * instruments[trip[0]]["lot"] * o.px if entry else 0
        if not execute(o, t):
            resting.append(o)

    def decide(part, t):
        f, closing, old, opening, new = part
        spec = instruments[f["coin"]]
        if closing:
            # exit the same fraction of our position as the wallet does of its own, whatever part of it we hold
            share = closing / abs(float(f["startPosition"]))
            flat = share > 1 - EPS
            for o in resting:
                if o.trip == old and o.entry:
                    o.lots = 0 if flat else int(o.lots * (1 - share) + EPS)
                    if o.lots < spec["min_lots"]:
                        o.lots = 0
            resting[:] = [o for o in resting if o.lots]
            free = pos.get(old, 0) - sum(o.lots for o in resting if o.trip == old and not o.entry)
            owed[old] = free if flat else owed[old] + share * (free - owed[old])
            lots = int(owed[old] + EPS)
            if lots and (flat or lots >= spec["min_lots"]):
                owed[old] -= lots
                send(f, old, lots, False, t)
        if opening:
            order = order_key(f)
            key = order, *new[:2]
            opened.setdefault(order, False)
            carry[key] += opening * scale / spec["lot"]
            s["wanted"] += opening * scale * float(f["px"])
            lots = int(carry[key] + EPS)
            if lots >= spec["min_lots"]:
                carry[key] -= lots
                opened[order] = True
                send(f, new, lots, True, t)

    for t in range(start, end + MINUTE, MINUTE):
        for coin, rate in rates.get(t, ()):
            for trip, lots in pos.items():
                if trip[0] == coin:
                    paid = trip[1] * rate * lots * instruments[coin]["lot"] * bar(coin, t)[0]
                    cash -= paid
                    by_trip[trip] -= paid
                    s["funding"] -= paid
        resting[:] = [o for o in resting if not execute(o, t)]
        for part in by_minute.get(t, ()):
            decide(part, t)
        if t == end:
            for trip, lots in list(pos.items()):
                s["closed_at_end"] += 1
                execute(SimpleNamespace(trip=trip, lots=lots, entry=False, buy=-trip[1], last=True), t)
        value = {trip: n * instruments[trip[0]]["lot"] * bar(trip[0], t)[3] for trip, n in pos.items()}
        gross = sum(value.values())
        equity = cash + sum(trip[1] * v for trip, v in value.items())
        peak, low = max(peak, equity), min(low, equity)
        s["max_dd"] = max(s["max_dd"], 1 - equity / peak)
        s["peak_gross"] = max(s["peak_gross"], gross)

    by_coin = Counter()
    for trip, pnl in by_trip.items():
        by_coin[trip[0]] += pnl
    total = sum(map(notional, window))
    skipped = [f for f in window if f["coin"] not in candles]
    return {
        "pnl": equity - capital, "max_dd": s["max_dd"],
        "skipped_share": sum(map(notional, skipped)) / total if total else 0.0,
        "skipped_profit": sum(map(net_profit, skipped)), "total_profit": sum(map(net_profit, window)),
        "fees": s["fees"], "funding": s["funding"], "trades": s["trades"], "orders": len(opened),
        "orders_below_min": sum(not sent for sent in opened.values()),
        "sent_share": s["sent"] / s["wanted"] if s["wanted"] else 0.0,
        "entry_fill_share": s["entered"] / s["sent"] if s["sent"] else 0.0,
        "exit_fallbacks": s["exit_fallbacks"], "closed_at_end": s["closed_at_end"],
        "left_open": sum(pos.values()), "peak_gross": s["peak_gross"], "leverage": s["peak_gross"] / capital,
        "lowest_equity": low, "by_coin": dict(by_coin), "by_trip": dict(by_trip), "scale": scale,
    }


def wallet_pnl(fills, paid, candles):
    """The wallet's own mark-to-market PnL on the replayed coins and window, including positions it already held."""
    start, end = bounds(candles)
    total, held, final = 0.0, {}, {}
    for f in in_order(fills):
        coin, before = f["coin"], float(f["startPosition"])
        if coin not in candles or f["time"] >= end + MINUTE:
            continue
        if f["time"] >= start:
            held.setdefault(coin, before)
            total -= signed(f) * float(f["px"]) + float(f["fee"])
        final[coin] = before + signed(f)
    for coin, size in final.items():
        first, opens, _, _, closes = candles[coin]
        total += size * closes[(end - first) // MINUTE] - held.get(coin, size) * opens[(start - first) // MINUTE]
    return total + sum(float(r["delta"]["usdc"]) for r in paid
                       if r["delta"]["coin"] in candles and start <= r["time"] < end + MINUTE)


def market(coins, start):
    """Contract sizes and funding rates, cached so that a rerun gives the same numbers."""
    path = DATA / "okx_market.json"
    cache = json.loads(path.read_text()) if path.exists() else {"instruments": {}, "funding": {}}
    missing = [c for c in coins if c not in cache["funding"]]
    if missing:
        opener = urllib.request.build_opener()
        opener.addheaders = [("User-Agent", "research-client/1.0")]  # OKX rejects urllib's default
        urllib.request.install_opener(opener)
        specs = {i["instId"]: i for i in okx("/public/instruments?instType=SWAP")}
        for coin in missing:
            inst, rows, after = okx_swap(coin), [], ""
            while not rows or int(rows[-1]["fundingTime"]) > start:
                batch = okx(f"/public/funding-rate-history?instId={inst}&limit=400{after}")
                if not batch:
                    break
                rows += batch
                after = f"&after={batch[-1]['fundingTime']}"
            i = specs[inst]
            cache["instruments"][coin] = {"lot": float(i["lotSz"]) * float(i["ctVal"]) * float(i["ctMult"]),
                                          "min_lots": round(float(i["minSz"]) / float(i["lotSz"]))}
            cache["funding"][coin] = [(int(r["fundingTime"]), float(r["realizedRate"])) for r in rows]
        save(path, cache)
    return cache["instruments"], {c: cache["funding"][c] for c in coins}


def main(addrs):
    def show(mode, base, r):
        print(mode, base, json.dumps({k: v for k, v in r.items() if k != "by_trip"}))

    for addr in addrs:
        def load(name):
            return json.loads((DATA / addr / f"{name}.json").read_text())

        # crypto only: stocks and commodities trade on prefixed dexes such as xyz:NVDA
        fills = [f for f in load("fills") + load("twap_fills") if ":" not in f["coin"]]
        candles = {p.stem: table(json.loads(p.read_text())) for p in sorted((DATA / "okx").glob("*.json"))
                   if any(f["coin"] == p.stem for f in fills)}
        start, end = bounds(candles)
        instruments, funding = market(candles, start)
        inside = [f for f in fills if start <= f["time"] < end + MINUTE]
        before = median_order([f for f in fills if f["time"] < start])
        print(json.dumps({
            "wallet": addr, "window_ms": [start, end], "median_before": before, "median_inside": median_order(inside),
            "wallet_pnl": wallet_pnl(fills, load("funding"), candles),
            "no_funding_at_start": [c for c, r in funding.items() if not r or r[-1][0] > start + 8 * 60 * MINUTE]}))
        for mode in ("taker", "maker"):
            base = 10
            r = run(fills, candles, mode, base, instruments=instruments, funding=funding)
            show(mode, base, r)
            while r["leverage"] > MAX_LEVERAGE:
                base *= MAX_LEVERAGE / r["leverage"] * 0.99
                r = run(fills, candles, mode, base, instruments=instruments, funding=funding)
            if base != 10:
                show(mode, f"{base:.4f} (leverage <= {MAX_LEVERAGE}x)", r)


if __name__ == "__main__":
    main(sys.argv[1:])
