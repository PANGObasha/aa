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
MAKER_FEE = 0.0002
TAKER_FEE = 0.0005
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


def run(fills, candles, mode, base_usd=10, capital=500, instruments=None, funding=None):
    """candles: {coin: table(rows)}, instruments: {coin: {lot (in coins), min_lots}}, funding: {coin: [(ms, rate)]}.

    Long and short are separate legs (OKX hedge mode), so an exit can never open a position.
    """
    start, end = bounds(candles)
    fills = sorted(fills, key=lambda f: f["time"])
    window = [f for f in fills if start <= f["time"] < end + MINUTE]
    # sizing may only use orders known before the window; without any, it falls back to all orders (look-ahead)
    scale = base_usd / (median_order([f for f in fills if f["time"] < start]) or median_order(fills))

    by_minute = defaultdict(list)
    for f in window:
        if f["coin"] in candles:
            by_minute[f["time"] // MINUTE * MINUTE].append(f)
    rates = defaultdict(list)
    for coin, rows in (funding or {}).items():
        for t, rate in rows:
            rates[t // MINUTE * MINUTE].append((coin, rate))

    pos = Counter()  # (coin, 1 long / -1 short) -> lots held
    resting = []  # orders waiting for a fill
    carry = Counter()  # (order, leg) -> part of a wallet order still below one tradable size
    owed = Counter()  # leg -> lots to exit, still below one tradable size
    opened = {}  # opening orders: key -> did we send anything
    by_coin = Counter()
    s = Counter()
    equity = peak = low = float(capital)

    def price(coin, t, column):
        return candles[coin][column][(t - candles[coin][0]) // MINUTE]

    def trade(o, px, fee_rate):
        """Entries add lots to the leg, exits remove them."""
        buy = o.leg[1] if o.entry else -o.leg[1]
        value = o.lots * instruments[o.leg[0]]["lot"] * px
        pos[o.leg] += o.lots if o.entry else -o.lots
        by_coin[o.leg[0]] -= buy * value + fee_rate * value
        s["fees"] += fee_rate * value
        s["trades"] += 1
        s["entered"] += value if o.entry else 0

    def at_market(o, px):
        buy = o.leg[1] if o.entry else -o.leg[1]
        trade(o, px * (1 + buy * SLIPPAGE), TAKER_FEE)

    def execute(o, t):
        """True when the order is finished."""
        coin = o.leg[0]
        if mode == "taker":
            at_market(o, price(coin, t, 1))
        elif t > o.time + REST_MINUTES * MINUTE:
            if not o.entry:
                s["exit_fallbacks"] += 1
                at_market(o, price(coin, t, 1))
        elif price(coin, t, 3) < o.px if (o.leg[1] == 1) == o.entry else price(coin, t, 2) > o.px:
            trade(o, o.px, MAKER_FEE)
        else:
            return False
        return True

    def send(f, leg, lots, entry, t):
        resting.append(SimpleNamespace(leg=leg, lots=lots, entry=entry, px=float(f["px"]), time=t))
        s["sent"] += lots * instruments[leg[0]]["lot"] * float(f["px"]) if entry else 0

    def decide(f, t):
        coin, before, change = f["coin"], float(f["startPosition"]), signed(f)
        spec = instruments[coin]
        closing = min(abs(before), abs(change)) if before * change < 0 else 0.0
        if closing:
            # exit the same fraction of our leg as the wallet does of its own, whatever part of it we hold
            leg, part = (coin, 1 if before > 0 else -1), closing / abs(before)
            flat = part > 1 - EPS
            for o in resting:
                if o.leg == leg and o.entry:
                    o.lots = 0 if flat else int(o.lots * (1 - part) + EPS)
                    if o.lots < spec["min_lots"]:
                        o.lots = 0
            resting[:] = [o for o in resting if o.lots]
            free = pos[leg] - sum(o.lots for o in resting if o.leg == leg and not o.entry)
            owed[leg] = free if flat else owed[leg] + part * (free - owed[leg])
            lots = int(owed[leg] + EPS)
            if lots and (flat or lots >= spec["min_lots"]):
                send(f, leg, lots, False, t)
                owed[leg] -= lots
        opening = abs(change) - closing
        if opening > EPS:
            leg, key = (coin, 1 if change > 0 else -1), order_key(f)
            opened.setdefault(key, False)
            carry[key, leg] += opening * scale / spec["lot"]
            s["wanted"] += opening * scale * float(f["px"])
            lots = int(carry[key, leg] + EPS)
            if lots >= spec["min_lots"]:
                send(f, leg, lots, True, t)
                carry[key, leg] -= lots
                opened[key] = True

    for t in range(start, end + MINUTE, MINUTE):
        for coin, rate in rates.get(t, ()):
            for side in (1, -1):
                if pos[coin, side]:
                    paid = side * rate * pos[coin, side] * instruments[coin]["lot"] * price(coin, t, 1)
                    by_coin[coin] -= paid
                    s["funding"] -= paid
        resting[:] = [o for o in resting if not execute(o, t)]
        for f in by_minute.get(t, ()):
            decide(f, t)
        if t == end:
            for leg, lots in list(pos.items()):
                if lots:
                    s["closed_at_end"] += 1
                    at_market(SimpleNamespace(leg=leg, lots=lots, entry=False), price(leg[0], t, 4))
        value = {leg: n * instruments[leg[0]]["lot"] * price(leg[0], t, 4) for leg, n in pos.items() if n}
        gross = sum(value.values())
        equity = capital + sum(by_coin.values()) + sum(leg[1] * v for leg, v in value.items())
        peak, low = max(peak, equity), min(low, equity)
        s["max_dd"] = max(s["max_dd"], 1 - equity / peak)
        s["peak_gross"] = max(s["peak_gross"], gross)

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
        "lowest_equity": low, "by_coin": dict(by_coin),
    }


def wallet_pnl(fills, paid, candles):
    """The wallet's own mark-to-market PnL on the replayed coins and window, including positions it already held."""
    start, end = bounds(candles)
    total, held, final = 0.0, {}, {}
    for f in sorted(fills, key=lambda f: f["time"]):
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
    for addr in addrs:
        def load(name):
            return json.loads((DATA / addr / f"{name}.json").read_text())

        fills = load("fills") + load("twap_fills")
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
            print(mode, base, json.dumps(r))
            while r["leverage"] > MAX_LEVERAGE:
                base *= MAX_LEVERAGE / r["leverage"] * 0.99
                r = run(fills, candles, mode, base, instruments=instruments, funding=funding)
            if base != 10:
                print(mode, f"{base:.4f} (leverage <= {MAX_LEVERAGE}x)", json.dumps(r))


if __name__ == "__main__":
    main(sys.argv[1:])
