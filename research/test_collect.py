from collect import okx_swap, page, same_asset

ROWS = [{"tid": i, "time": t} for i, t in enumerate([1, 2, 2, 3, 4, 4, 5])]


def fetch(start):
    return [r for r in ROWS if r["time"] >= start][:3]


assert page(fetch, 0, 3, lambda r: r["tid"]) == ROWS

try:
    page(lambda s: [{"tid": i, "time": 7} for i in range(3)], 7, 3, lambda r: r["tid"])
    raise SystemExit("expected RuntimeError")
except RuntimeError:
    pass

assert okx_swap("xyz:NVDA") == okx_swap("NVDA") == "NVDA-USDT-SWAP"
row = [["60000", "0", "0", "0", "100"]]
assert same_asset([{"time": 61000, "px": "100.5"}], row)
assert not same_asset([{"time": 61000, "px": "150"}], row)
assert not same_asset([{"time": 999000, "px": "100"}], row)
print("ok")

# concurrent callers queue behind each other instead of sharing one slot
import os
import tempfile
from hl import reserve

slot = os.path.join(tempfile.mkdtemp(), "slot")
assert reserve(5, slot) == 0 and 4.9 < reserve(1, slot) <= 5 and 5.9 < reserve(1, slot) <= 6
import json
import pathlib
import tempfile

from collect import covers

DAY = 86_400_000
saved = pathlib.Path(tempfile.mkdtemp()) / "X.json"
assert not covers(saved, 0, DAY)
saved.write_text(json.dumps([["0"], [str(10 * DAY)]]))
assert covers(saved, 0, 10 * DAY) and covers(saved, 0, 11 * DAY)
assert not covers(saved, 0, 12 * DAY) and not covers(saved, -2 * DAY, 10 * DAY)
print("ok")
