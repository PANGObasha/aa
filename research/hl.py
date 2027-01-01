"""Read-only Hyperliquid API access."""
import json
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


def info(body):
    time.sleep(1.2)  # stay under the per-IP weight limit
    return get(INFO, body)
