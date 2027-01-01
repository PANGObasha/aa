"""OKX public lead traders: collect history, score consistency. Read-only.

python3 okx_leads.py           collect (about 20 minutes) then score
python3 okx_leads.py --score   score the saved raw file again
"""
import json
import sys
import time
import urllib.request
from pathlib import Path
from statistics import correlation, median

API = "https://www.okx.com/api/v5/"
RAW = Path(__file__).parent / "data/okx_leads_raw.json"
OUT = Path(__file__).parent / "data/okx_leads.json"


def get(path):
    for attempt in range(5):
        time.sleep(0.75)
        try:
            req = urllib.request.Request(API + path, headers={"User-Agent": "research-client/1.0"})
            r = json.load(urllib.request.urlopen(req, timeout=30))
            if r["code"] == "0":
                return r["data"]
            err = r["code"]
        except OSError as e:
            err = e
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"{path}: {err}")


def collect():
    traders, page = {}, 1
    while True:
        d = get(f"copytrading/public-lead-traders?instType=SWAP&limit=20&page={page}")[0]
        traders.update((x["uniqueCode"], x) for x in d["ranks"])
        if page >= int(d["totalPage"]):
            break
        page += 1
    detail = {}
    for u in [u for u, x in traders.items() if int(x["leadDays"]) >= 180]:
        q = f"?instType=SWAP&uniqueCode={u}"
        detail[u] = {"pnl365": get(f"copytrading/public-pnl{q}&lastDays=4"),
                     "stats4": get(f"copytrading/public-stats{q}&lastDays=4"),
                     "weekly": get(f"copytrading/public-weekly-pnl{q}"),
                     "ccy": get(f"copytrading/public-preference-currency{q}")}
    RAW.write_text(json.dumps({"at": time.time(), "traders": traders, "detail": detail}))


def drawdown(equity):
    peak = equity[0]
    worst = 0.0
    for e in equity:
        peak = max(peak, e)
        worst = max(worst, 1 - e / peak)
    return min(worst, 1.0)


def rows(points):
    return sorted(points, key=lambda x: int(x["beginTs"]))


def score(d, category, btc):
    """pnlRatio = pnl / investAmt, one fixed base per window, so the year is simple
    return on that base. Weekly ratios use a base that rolls, so they compound."""
    pts = rows(d["pnl365"])
    cum = [float(x["pnl"]) for x in pts]
    first = next((i for i, v in enumerate(cum) if v), None)
    base = float(d["stats4"][0]["investAmt"]) if d["stats4"] else 0
    if first is None or base <= 0:
        return None
    pts, cum = pts[max(first - 1, 0):], cum[max(first - 1, 0):]
    daily = [b - a for a, b in zip(cum, cum[1:])]
    if len(daily) < 30:
        return None
    # 30-day blocks counted back from today; a leftover under 15 days is ignored
    blocks = [sum(daily[max(0, e - 30):e]) for e in range(len(daily), 14, -30)][::-1]
    total = cum[-1] - cum[0]
    weeks = [float(x["pnlRatio"]) for x in rows(d["weekly"])]
    index = [1.0]
    for r in weeks:
        index.append(index[-1] * max(0, 1 + r))
    bases = [float(x["pnl"]) / float(x["pnlRatio"]) for x in d["weekly"] if float(x["pnlRatio"])]
    pairs = [(p, btc[x["beginTs"]]) for p, x in zip(daily, pts[1:]) if x["beginTs"] in btc]
    moves = len(pairs) > 30 and len({p for p, _ in pairs}) > 1
    share = lambda want: sum(float(x["ratio"]) for x in d["ccy"] if want(x["ccy"]))
    s = {
        "days": len(daily), "active_days": sum(x != 0 for x in daily), "invest_base": base,
        "monthly": total / base / len(daily) * 30, "total_pnl": total,
        "blocks": [round(x / base, 4) for x in blocks],
        "pos_blocks": sum(x > 0 for x in blocks) / len(blocks),
        "top_block_share": max(blocks) / total if total > 0 else None,
        "max_dd": drawdown([base + x - cum[0] for x in cum]),
        "weeks_pos": sum(r > 0 for r in weeks) / len(weeks) if weeks else 0,
        "weeks_ret": index[-1] - 1, "weeks_dd": drawdown(index),
        "weekly_base": median(bases) if bases else None,
        "noncrypto": share(lambda c: c != "Other" and category.get(c, "1") != "1"),
        "other": share(lambda c: c == "Other"),
        "btc_corr": correlation(*zip(*pairs)) if moves else None, "ccy": d["ccy"],
    }
    s["fails"] = [name for name, bad in [
        ("days", s["days"] < 180), ("idle", s["active_days"] < 90), ("return", s["monthly"] < 0.01),
        ("months", s["pos_blocks"] < 0.6), ("dd_year", s["max_dd"] > 0.3), ("dd_12w", s["weeks_dd"] > 0.3),
        ("recent", s["weeks_ret"] <= 0), ("noncrypto", s["noncrypto"] > 0.2),
        ("one_month", total <= 0 or s["top_block_share"] > 0.5)] if bad]
    return s


def main():
    if "--score" not in sys.argv:
        collect()
    raw = json.loads(RAW.read_text())
    category = {x["instId"].split("-")[0]: x["instCategory"] for x in get("public/instruments?instType=SWAP")}
    btc, after = {}, ""
    for _ in range(4):  # 1D bars open at 16:00 UTC, like the daily pnl points
        for c in get(f"market/history-candles?instId=BTC-USDT-SWAP&bar=1D&limit=100{after}"):
            btc[c[0]] = float(c[4]) / float(c[1]) - 1
            after = f"&after={c[0]}"
    out = []
    for u, d in raw["detail"].items():
        if s := score(d, category, btc):
            out.append({"uniqueCode": u, "nick": raw["traders"][u]["nickName"],
                        "lead_days": int(raw["traders"][u]["leadDays"]), **s})
    out.sort(key=lambda s: (len(s["fails"]), -s["pos_blocks"], s["max_dd"]))
    OUT.write_text(json.dumps({"at": raw["at"], "listed": len(raw["traders"]), "traders": out}, ensure_ascii=False, indent=1))
    for s in out:
        if len(s["fails"]) <= 1:
            print(s["uniqueCode"], s["nick"][:12], f"{s['days']}d act{s['active_days']} base{s['invest_base']:.0f}/{s['weekly_base'] or 0:.0f} mo{s['monthly']:.1%}"
                  f" pos{s['pos_blocks']:.0%}of{len(s['blocks'])} dd{s['max_dd']:.0%} 12w{s['weeks_ret']:+.0%} dd{s['weeks_dd']:.0%}"
                  f" top{s['top_block_share'] or 9:.2f} nc{s['noncrypto']:.2f} oth{s['other']:.2f} btc{s['btc_corr'] or 0:+.2f}", s["fails"])


if __name__ == "__main__":
    main()
