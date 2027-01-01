"""Phase 1b: reject shortlist wallets for the reasons Team B found (claims/001)."""
import json
import urllib.request
from statistics import median

import hl
from backtest import in_order
from collect import DATA, okx, okx_swap, page, save


def replay(fills):
    """Trip PnLs, share of adds made underwater, and worst mark-to-fill drop in USD.

    shortcut: positions are marked only at the wallet's own fills, so the drop
    is a lower bound; mark to candles for a wallet that survives.
    """
    entry, size_now, mark, trip, opened = {}, {}, {}, {}, {}
    trips, holds = [], []
    realised = peak = drop = adds = under = 0.0
    peak_time = drop_from = 0
    for f in in_order(fills):
        coin, px, size = f["coin"], float(f["px"]), float(f["sz"])
        move = size if f["side"] == "B" else -size
        start = float(f["startPosition"])
        end = start + move
        if abs(end) < size * 1e-6:
            end = 0.0
        net = float(f["closedPnl"]) - float(f["fee"])
        realised += net
        if start == 0:
            entry[coin], trip[coin], opened[coin] = px, 0.0, f["time"]
        if coin in entry:  # otherwise opened before the history starts
            if start * move > 0:
                adds += size * px
                if (px - entry[coin]) * start < 0:
                    under += size * px
                entry[coin] = (entry[coin] * abs(start) + px * size) / abs(end)
            trip[coin] += net
            if start and end * start <= 0:
                trips.append(trip.pop(coin))
                holds.append((f["time"] - opened.pop(coin)) / 1000)
                del entry[coin]
                if end:
                    entry[coin], trip[coin], opened[coin] = px, 0.0, f["time"]
            size_now[coin], mark[coin] = end, px
        equity = realised + sum(size_now[c] * (mark[c] - entry[c]) for c in entry)
        if equity >= peak:
            peak, peak_time = equity, f["time"]
        if peak - equity > drop:
            drop, drop_from = peak - equity, peak_time
    return {"trips": trips, "holds": holds, "drop": drop, "drop_from": drop_from,
            "underwater_adds": under / adds if adds else 0.0}


def crypto(fills):
    """Main-dex perps only: stocks and commodities trade on prefixed dexes such as xyz:NVDA."""
    return [f for f in fills if f["coin"][0] not in "@#" and "/" not in f["coin"] and ":" not in f["coin"]]


def notional(fills):
    return sum(float(f["px"]) * float(f["sz"]) for f in fills)


def okx_share(fills, swaps):
    return notional([f for f in fills if okx_swap(f["coin"]) in swaps]) / (notional(fills) or 1)


def value_at(history, ms):
    """Account value at the sample nearest to ms: a drop must be judged by the account size of its own time."""
    return float(min(history, key=lambda h: abs(h[0] - ms))[1])


def vet(row, swaps):
    addr = row["address"]

    def ask(kind, **extra):
        return hl.info({"type": kind, "user": addr, **extra})

    # cheap checks first: full history costs about a minute of rate limit per wallet
    everything = ask("userFills")
    recent = crypto(everything)
    crypto_share = notional(recent) / (notional(everything) or 1)
    share = okx_share(recent, swaps)
    dexes = {f["coin"].split(":")[0] for f in everything if ":" in f["coin"]} | {""}
    portfolio = dict(ask("portfolio"))
    equity = median(float(v) for _, v in portfolio["month"]["accountValueHistory"])
    open_pnl = sum(float(p["position"]["unrealizedPnl"]) for d in dexes
                   for p in ask("clearinghouseState", dex=d)["assetPositions"]) / equity
    v = {"address": addr, "monthly": row["monthly"], "recent_monthly": row["recent_monthly"],
         "equity": equity, "crypto_share": crypto_share, "okx_share": share, "open_pnl_share": open_pnl}
    early = [name for name, bad in {"not crypto": crypto_share < 0.7, "mostly not on OKX": share < 0.5, "open loss >5%": open_pnl < -0.05}.items()
             if bad]
    if early:
        return {**v, "reasons": early}

    saved = DATA / addr / "fills.json"
    if saved.exists():
        fills = json.loads(saved.read_text()) + json.loads((DATA / addr / "twap_fills.json").read_text())
    else:
        fills = page(lambda s: ask("userFillsByTime", startTime=s), 0, 2000, lambda r: r["tid"])
        twap = page(lambda s: [r["fill"] for r in ask("userTwapSliceFillsByTime", startTime=s)], 0, 2000,
                    lambda r: r["tid"])
        save(DATA / addr / "twap_fills.json", twap)
        save(saved, fills)
        fills += twap
    fills = crypto(fills)
    r = replay(fills)
    trips = sorted(r["trips"])
    days = (max(f["time"] for f in fills) - min(f["time"] for f in fills)) / 86_400_000
    v |= {"fill_days": days, "trips": len(trips), "trips_per_day": len(trips) / max(days, 1),
          "hold_min": median(r["holds"]) / 60 if trips else 0, "win": sum(t > 0 for t in trips) / max(len(trips), 1),
          "maker": sum(not f["crossed"] for f in fills) / len(fills), "net": sum(trips),
          "net_monthly": sum(trips) / equity / max(days / 30.44, 1),
          "net_without_top10": sum(trips[:-10]), "underwater_adds": r["underwater_adds"],
          "drop_share": r["drop"] / max(value_at(portfolio["allTime"]["accountValueHistory"], r["drop_from"]), 1)}
    return {**v, "reasons": [name for name, bad in {
        "too few trips": len(trips) < 100,
        "profit is 10 lucky trips": v["net_without_top10"] <= 0,
        "averages down": v["underwater_adds"] > 0.5,
        "drawdown >30%": v["drop_share"] > 0.30}.items() if bad]}


def main():
    opener = urllib.request.build_opener()
    opener.addheaders = [("User-Agent", "research-client/1.0")]  # OKX rejects urllib's default
    urllib.request.install_opener(opener)
    swaps = {i["instId"] for i in okx("/public/instruments?instType=SWAP")}
    out = []
    for row in json.loads((DATA / "shortlist.json").read_text()):
        try:
            v = vet(row, swaps)
        except Exception as e:  # one bad wallet must not lose the run
            print("error", row["address"], repr(e), flush=True)
            continue
        out.append(v)
        save(DATA / "vetted.json", out)
        print(v["reasons"] or "PASS", json.dumps({k: round(x, 2) if isinstance(x, float) else x
                                                 for k, x in v.items() if k != "reasons"}), flush=True)


if __name__ == "__main__":
    main()
