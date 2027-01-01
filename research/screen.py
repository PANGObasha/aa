"""Phase 1: leaderboard -> consistent, copyable wallets (research/data/shortlist.json)."""
import json
import pathlib
import sys

from hl import LEADERBOARD, get, info
from metrics import median_hold_s, passes, stats

CHECK = int(sys.argv[1]) if len(sys.argv) > 1 else 600
OUT = pathlib.Path(__file__).parent / "data"


def active(row):
    w = dict(row["windowPerformances"])
    value = float(row["accountValue"])
    return (value >= 50_000 and float(w["allTime"]["pnl"]) > 0
            and float(w["month"]["vlm"]) >= 5 * value)


def measure(addrs):
    """Stats per wallet, saved as it goes: rerunning continues. Delete stats.json for a fresh scan."""
    path = OUT / "stats.json"
    OUT.mkdir(exist_ok=True)
    every = json.loads(path.read_text()) if path.exists() else {}
    for n, addr in enumerate(addrs, 1):
        if addr not in every:
            try:
                hist = dict(info({"type": "portfolio", "user": addr}))["allTime"]
                every[addr] = stats(hist["accountValueHistory"], hist["pnlHistory"])
            except Exception as e:  # one bad wallet must not lose the run
                print("error", addr, e, flush=True)
        if n % 50 == 0 or n == len(addrs):
            part = path.with_suffix(".part")  # a kill while writing must not lose the file
            part.write_text(json.dumps(every))
            part.replace(path)
            print(f"{n} measured, {sum(map(passes, every.values()))} passed", flush=True)
    return every


def main():
    rows = [r for r in get(LEADERBOARD)["leaderboardRows"] if active(r)]
    rows.sort(key=lambda r: float(dict(r["windowPerformances"])["allTime"]["roi"]), reverse=True)
    print(f"active wallets: {len(rows)}, checking top {min(CHECK, len(rows))} by all-time ROI", flush=True)
    every = measure([r["ethAddress"] for r in rows[:CHECK]])
    found, errors = [], 0
    for addr, s in every.items():
        if not passes(s):
            continue
        try:
            fills = info({"type": "userFills", "user": addr})
            hold = median_hold_s(fills)
            if hold is not None and hold >= 180:
                found.append({
                    "address": addr, **s, "hold_s": hold,
                    "maker": sum(not f["crossed"] for f in fills) / len(fills),
                    "fills_span_days": (fills[0]["time"] - fills[-1]["time"]) / 86_400_000,
                    "coins": sorted({f["coin"] for f in fills}),
                })
        except Exception as e:
            errors += 1
            print("error", addr, e, flush=True)
    found.sort(key=lambda r: (-r["maker"], r["max_dd"]))
    (OUT / "shortlist.json").write_text(json.dumps(found, indent=1))
    print(f"done: {len(found)} passed, {errors} errors")


if __name__ == "__main__":
    main()
