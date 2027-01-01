"""Phase 3: record one wallet's order events and the book around them: python3 research/record.py 0xADDR COIN ..."""
import json
import sys
import time

import hl
from collect import DATA


def new_events(rows, seen):
    """Order events not recorded yet. An order reports each status once, so (oid, status) identifies an event."""
    fresh = [r for r in rows if (r["order"]["oid"], r["status"]) not in seen]
    seen.update((r["order"]["oid"], r["status"]) for r in fresh)
    return fresh


def main(addr, coins, every=10, orders_every=600):
    out = DATA / addr / "live"
    out.mkdir(parents=True, exist_ok=True)
    path, seen = out / "orders.jsonl", set()
    if path.exists():
        new_events([json.loads(line) for line in path.open()], seen)
    due = 0
    while True:
        try:
            if time.time() >= due:
                with path.open("a") as f:
                    for r in new_events(hl.info({"type": "historicalOrders", "user": addr}), seen):
                        f.write(json.dumps(r) + "\n")
                due = time.time() + orders_every
            with (out / "book.jsonl").open("a") as f:
                for c in coins:
                    f.write(json.dumps(hl.info({"type": "l2Book", "coin": c})) + "\n")
        except Exception as e:  # keep recording through network errors
            print(time.strftime("%F %T"), repr(e), flush=True)
        time.sleep(every)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
