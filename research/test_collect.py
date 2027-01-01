from collect import page

ROWS = [{"tid": i, "time": t} for i, t in enumerate([1, 2, 2, 3, 4, 4, 5])]


def fetch(start):
    return [r for r in ROWS if r["time"] >= start][:3]


assert page(fetch, 0, 3, lambda r: r["tid"]) == ROWS

try:
    page(lambda s: [{"tid": i, "time": 7} for i in range(3)], 7, 3, lambda r: r["tid"])
    raise SystemExit("expected RuntimeError")
except RuntimeError:
    pass
print("ok")
