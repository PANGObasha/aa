"""Save raw Hyperliquid history and OKX 1m candles: python3 research/collect.py 0xADDR ..."""
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import hl

DATA = Path(__file__).parent / "data"
OKX = "https://www.okx.com/api/v5"
MINUTE = 60_000
WORKERS = 5
MAX_WINDOW = 60 * 24 * 60 * MINUTE  # shortcut: last 60 days of candles only, raise for a longer backtest


def page(fetch, start, size, key):
    """Oldest-first pages; startTime is inclusive, so pages overlap by one timestamp and are deduplicated."""
    rows = {}
    while True:
        batch = fetch(start)
        rows.update((key(r), r) for r in batch)
        if len(batch) < size:
            return sorted(rows.values(), key=lambda r: r["time"])
        last = max(r["time"] for r in batch)
        if last <= start:
            raise RuntimeError(f"a full page shares timestamp {start}; paging would lose rows")
        start = last


def save(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows))


def okx(path):
    r = hl.get(OKX + path)
    if r["code"] != "0":
        raise RuntimeError(f"OKX {path}: {r['code']} {r['msg']}")
    return r["data"]


def candles(coin, start, end):
    rows, after = [], end + MINUTE
    while after > start:
        time.sleep(WORKERS / 10)  # documented limit: 20 requests per 2 seconds per IP
        batch = okx(f"/market/history-candles?instId={coin}-USDT-SWAP&bar=1m&limit=300&after={after}")
        if not batch:
            break
        rows += batch
        after = int(batch[-1][0])
    return [r for r in reversed(rows) if int(r[0]) >= start]


def wallet(addr):
    def ask(kind, **extra):
        return hl.info({"type": kind, "user": addr, **extra})

    fills = page(lambda s: ask("userFillsByTime", startTime=s), 0, 2000, lambda r: r["tid"])
    funding = page(lambda s: ask("userFunding", startTime=s), fills[0]["time"] if fills else 0, 500,
                   lambda r: json.dumps(r, sort_keys=True))
    # TWAP child fills are not in userFillsByTime
    twap = page(lambda s: [{**r["fill"], "twapId": r["twapId"]} for r in ask("userTwapSliceFillsByTime", startTime=s)],
                0, 2000, lambda r: r["tid"])
    out = DATA / addr
    save(out / "fills.json", fills)
    save(out / "funding.json", funding)
    save(out / "twap_fills.json", twap)
    for name, kind in {"orders": "historicalOrders", "open_orders": "frontendOpenOrders",
                       "state": "clearinghouseState", "spot_state": "spotClearinghouseState",
                       "portfolio": "portfolio", "twap_history": "twapHistory"}.items():
        save(out / f"{name}.json", ask(kind))
    print(addr, len(fills), "fills,", len(twap), "TWAP fills,", len(funding), "funding rows", flush=True)
    return fills


def main(addrs):
    for a in addrs:
        if not re.fullmatch(r"0x[0-9a-f]{40}", a):
            sys.exit(f"not a lowercase wallet address: {a}")
    # OKX rejects urllib's default User-Agent (403, error 1010)
    opener = urllib.request.build_opener()
    opener.addheaders = [("User-Agent", "research-client/1.0")]
    urllib.request.install_opener(opener)

    fills = [f for a in addrs for f in wallet(a)]
    perps = {c["name"] for c in hl.info({"type": "meta"})["universe"]}
    swaps = {i["instId"] for i in okx("/public/instruments?instType=SWAP")}
    traded = {f["coin"] for f in fills}
    main_dex = traded & perps
    listed = {c for c in main_dex if f"{c}-USDT-SWAP" in swaps}
    print("not main-dex perps:", sorted(traded - perps))
    print("no OKX swap:", sorted(main_dex - listed), flush=True)
    if not listed:
        return
    end = max(f["time"] for f in fills) // MINUTE * MINUTE
    start = max(min(f["time"] for f in fills) // MINUTE * MINUTE, end - MAX_WINDOW)

    def coin_candles(coin):
        rows = candles(coin, start, end)
        save(DATA / "okx" / f"{coin}.json", rows)
        print(coin, len(rows), "of", (end - start) // MINUTE + 1, "minutes", flush=True)

    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(coin_candles, sorted(listed)))


if __name__ == "__main__":
    main(sys.argv[1:])
