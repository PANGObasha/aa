"""Read-only Hyperliquid API access."""
import fcntl
import json
import os
import tempfile
import time
import urllib.error
import urllib.request

INFO = "https://api.hyperliquid.xyz/info"
LEADERBOARD = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"


def get(url, body=None, tries=5):
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data, {"Content-Type": "application/json"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.URLError as e:
            code = getattr(e, "code", None)
            if attempt == tries - 1 or (code and code != 429 and code < 500):
                raise
            time.sleep(10 * (attempt + 1))


# Seconds of the shared 1200-weight-per-minute IP budget each call uses; long lists cost extra per row
COST = {"clearinghouseState": 0.2, "spotClearinghouseState": 0.2, "l2Book": 0.2, "allMids": 0.2,
        "userFills": 6, "userFillsByTime": 6, "userTwapSliceFillsByTime": 6, "historicalOrders": 6, "userFunding": 3}
SLOT = os.path.join(tempfile.gettempdir(), "hl_next_slot")


def reserve(cost, path=SLOT):
    """Seconds to wait for this call's turn; shared by every process on this machine."""
    with open(path, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        now = time.time()
        start = max(now, float(f.read() or 0))
        f.truncate(0)
        f.write(str(start + cost))
    return start - now


def info(body):
    time.sleep(reserve(COST.get(body["type"], 1.2)))
    return get(INFO, body)
