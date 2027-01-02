"""Starts the Cold Process copy on OKX with real money.

    python run.py check    test the keys, the account and the config; places no order
    python run.py start    the same checks, then trade live

Reads .env (keys) and config.toml (every trading setting), writes Passivbot's own files and starts Passivbot v8.2.1.
"""
import base64
import datetime
import hashlib
import hmac
import json
import os
import subprocess
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE = HERE / "passivbot"
USER = "cold_okx"
HIS_LIMIT = 1.248  # his largest position, as a multiple of his account

# The same steps Passivbot takes at a live start: is it fully built, and does it accept the config?
ENGINE_CHECK = """
import sys
sys.path.insert(0, "src")
import rust_utils
rust_utils.check_and_maybe_compile(fail_on_stale=True)
from config import load_input_config, prepare_config
source, path, raw = load_input_config(sys.argv[1])
prepare_config(source, base_config_path=path, live_only=True, target="live", raw_snapshot=raw)
"""


def read_env(path):
    rows = (line.strip() for line in path.read_text().splitlines())
    pairs = (row.partition("=")[::2] for row in rows if row and not row.startswith("#"))
    values = {k.strip(): v.strip() for k, v in pairs}
    return {k: v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'" else v for k, v in values.items()}


def coins_on(settings):
    """Coins of every pair group that is switched on, in file order."""
    coins = [c.upper() for g in settings["pairs"].values() if g["on"] for c in g["coins"]]
    if not coins or len(coins) != len(set(coins)):
        raise SystemExit("config.toml: switch on at least one pair group, and list each coin only once")
    return coins


def side(s, limit):
    """Our settings in Passivbot's layout for one side."""
    entry, close, cut, pick = s["entry"], s["exit"], s["loss_cut"], s["coin_choice"]
    return {
        "risk": {
            "n_positions": s["size"]["coins_at_once"], "total_wallet_exposure_limit": limit, "we_excess_allowance_pct": 0.0,
            "position_exposure_enforcer_enabled": False, "total_exposure_enforcer_enabled": False,
        },
        "entry_cooldown": {
            "base_duration_minutes": 0.0, "min_duration_minutes": 0.0, "max_duration_minutes": None,
            "weights_minutes": {"exposure_ratio": 0.0, "adverse_directionality": 0.0},
        },
        "forager": {
            "score_weights": {"volume": pick["weight_volume"], "ema_readiness": pick["weight_ema_readiness"],
                              "volatility": pick["weight_volatility"], "unilateralness": 0.0},
            "volume_ema_span_1m": pick["volume_ema_minutes"], "volatility_ema_span_1m": pick["volatility_ema_minutes"],
            "volume_drop_pct": pick["volume_drop_pct"],
        },
        "unstuck": {
            "enabled": cut["on"], "threshold": cut["threshold"], "close_pct": cut["close_pct"], "ema_dist": cut["ema_dist"],
            "loss_allowance_pct": cut["loss_allowance_pct"], "ema_gating_enabled": True,
            "ema_span_0": cut["ema_span_0"], "ema_span_1": cut["ema_span_1"],
        },
        "hsl": {"enabled": False},  # he uses no account-wide stop
        "strategy": {"trailing_grid_v7": {
            "ema_span_0": entry["ema_span_0"], "ema_span_1": entry["ema_span_1"],
            "entry": {k: v for k, v in entry.items() if not k.startswith("ema_span")}, "close": dict(close),
        }},
    }


def position_limit(s, balance, saved):
    """Largest position as a multiple of the balance. Every order of his ladder is a fixed share of this limit, so the
    first order in dollars decides all the others. saved: the limit of an earlier start. It is kept until the user changes
    the numbers it came from, because a new limit after a loss would make the bot buy more of a losing coin."""
    first, share = s["size"]["first_order_usd"], s["entry"]["initial_qty_pct"]
    if not first > 0:
        raise SystemExit("config.toml: set first_order_usd, the size of the first order in dollars")
    if saved.get("first_order_usd") == first and saved.get("initial_qty_pct") == share:
        return saved["limit"]
    return first / (balance * share)


def merge(base, patch):
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict) and k != "strategy":
            merge(base[k], v)
        else:
            base[k] = v
    return base


def override(o, limit):
    """One [coin.X] table: a smaller position, another leverage, or its own entry/exit numbers."""
    long = {}
    if "size_factor" in o:
        long["wallet_exposure_limit"] = limit * o["size_factor"]
    strategy = {new: o[ours] for ours, new in (("entry", "entry"), ("exit", "close")) if ours in o}
    if strategy:
        long["strategy"] = {"trailing_grid_v7": strategy}
    out = {"bot": {"long": long}} if long else {}
    if "leverage" in o:
        out["live"] = {"leverage": o["leverage"]}
    unknown = set(o) - {"size_factor", "leverage", "entry", "exit"}
    if unknown:
        raise SystemExit(f"config.toml: unknown setting in a [coin] table: {sorted(unknown)}")
    return out


def build_config(s, base, limit):
    """base: the example config that ships with the engine, so every setting we do not use keeps a valid value."""
    coins = coins_on(s)
    stray = {c.upper() for c in s.get("coin", {})} - {c.upper() for g in s["pairs"].values() for c in g["coins"]}
    if stray:
        raise SystemExit(f"config.toml: [coin] tables for coins that are in no pair group: {sorted(stray)}")
    live = {
        "user": USER, "strategy_kind": "trailing_grid_v7", "approved_coins": {"long": coins, "short": []},
        "ignored_coins": {"long": [], "short": []}, "leverage": s["size"]["leverage"],
        "margin_mode_preference": s["size"]["margin_mode"], "minimum_coin_age_days": s["coin_choice"]["minimum_coin_age_days"],
        "forager_score_hysteresis_pct": s["coin_choice"]["score_hysteresis_pct"], "pnls_max_lookback_days": s["loss_cut"]["lookback_days"],
        "execution_delay_seconds": s["orders"]["execution_delay_seconds"], "time_in_force": s["orders"]["time_in_force"],
        "market_orders_allowed": s["orders"]["market_orders_allowed"],
        "filter_by_min_effective_cost": s["orders"]["skip_coins_with_large_minimum"],
        "balance_hysteresis_snap_pct": s["orders"]["balance_hysteresis_snap_pct"],
        "max_ohlcv_fetches_per_minute": s["coin_choice"]["candle_requests_per_minute"],
        "order_match_tolerance_pct": s["orders"]["order_match_tolerance_pct"],
        "max_n_creations_per_batch": s["orders"]["max_n_creations_per_batch"],
        "order_replacement_churn_gate_activation_count": s["orders"]["replacement_limit_per_10_min"],
    }
    bot = {"long": side(s, limit * s["size"]["coins_at_once"]), "short": side(s, 0.0)}
    merged = merge(json.loads(json.dumps(base)), {"bot": bot, "live": live})
    merged["coin_overrides"] = {c.upper(): override(o, limit) for c, o in s.get("coin", {}).items() if c.upper() in coins}
    return merged


def okx(env, path):
    """One signed read from OKX."""
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    sign = base64.b64encode(hmac.new(env["OKX_API_SECRET"].encode(), f"{now}GET{path}".encode(), hashlib.sha256).digest()).decode()
    request = urllib.request.Request("https://www.okx.com" + path, headers={
        "OK-ACCESS-KEY": env["OKX_API_KEY"], "OK-ACCESS-SIGN": sign, "OK-ACCESS-TIMESTAMP": now,
        "OK-ACCESS-PASSPHRASE": env["OKX_API_PASSPHRASE"], "User-Agent": "cold-okx/1.0"})
    try:
        answer = json.load(urllib.request.urlopen(request, timeout=15))
    except urllib.error.HTTPError as e:
        try:
            answer = json.loads(e.read())
        except ValueError:
            answer = {"code": e.code, "msg": e.reason}
    except (OSError, ValueError) as e:
        raise SystemExit(f"NOT STARTED, no answer from OKX: {e}")
    if answer.get("code") != "0":
        raise SystemExit(f"NOT STARTED, OKX answered: {answer.get('code')} {answer.get('msg')}")
    return answer["data"]


def account_problems(account, balance, limit, positions, settings):
    """(what stops the start, what only needs a warning)"""
    stop, warn = [], []
    permissions = account.get("perm", "")
    if "trade" not in permissions:
        stop.append("the API key has no Trade permission")
    if "withdraw" in permissions:
        warn.append("the API key can WITHDRAW money: make a new key with Read and Trade only")
    if account.get("acctLv") == "1":
        stop.append("the OKX account is in Spot mode: switch it to Futures mode (Trade > Settings > Account mode)")
    if account.get("posMode") != "long_short_mode":
        stop.append("the OKX position mode is one-way: switch it to Hedge mode (Futures > Settings > Position mode)")
    largest = limit * settings["size"]["coins_at_once"]
    if largest > 0.9 * settings["size"]["leverage"]:
        stop.append(f"a full ladder is {largest:.1f}x your account, more than {settings['size']['leverage']}x leverage can hold: lower first_order_usd")
    if largest > HIS_LIMIT * 1.01:
        warn.append(f"a full ladder is {largest:.2f}x your account, he stops at {HIS_LIMIT}x. His proportion for you is a first order of "
                    f"{balance * HIS_LIMIT * settings['entry']['initial_qty_pct']:.2f} USD")
    ours = set(coins_on(settings))
    other = sorted({p["instId"] for p in positions if float(p.get("pos") or 0) and p["instId"].split("-")[0] not in ours})
    if other:
        warn.append(f"open positions outside your pairs, the bot will manage and close them too: {other}. Use a separate sub-account")
    return stop, warn


def main(action):
    if action not in ("check", "start"):
        raise SystemExit(__doc__)
    env, settings = read_env(HERE / ".env"), tomllib.loads((HERE / "config.toml").read_text())
    missing = [k for k in ("OKX_API_KEY", "OKX_API_SECRET", "OKX_API_PASSPHRASE") if not env.get(k)]
    if missing:
        raise SystemExit(f".env: fill in {', '.join(missing)}")
    account = okx(env, "/api/v5/account/balance")[0]
    balance = float(account.get("totalEq") or 0) - sum(float(d.get("upl") or 0) for d in account.get("details", []))  # as Passivbot counts it
    if balance <= 0:
        raise SystemExit("NOT STARTED: the OKX trading account is empty")
    limit_file = HERE / "position-limit.json"
    limit = position_limit(settings, balance, json.loads(limit_file.read_text()) if limit_file.exists() else {})
    stop, warn = account_problems(okx(env, "/api/v5/account/config")[0], balance, limit, okx(env, "/api/v5/account/positions"), settings)
    print(f"balance {balance:,.2f} USD | first order now {balance * limit * settings['entry']['initial_qty_pct']:,.2f} USD | "
          f"largest position {balance * limit:,.2f} USD ({limit:.2f}x) | {len(coins_on(settings))} pairs")
    for line in warn:
        print("WARNING:", line)
    if stop:
        raise SystemExit("NOT STARTED: " + "; ".join(stop))

    base = json.loads((ENGINE / "configs/examples/default_trailing_martingale_long.json").read_text())
    config = HERE / "passivbot-config.json"
    config.write_text(json.dumps(build_config(settings, base, limit), indent=1))
    bot = str(ENGINE / "venv/bin/passivbot")
    checked = subprocess.run([str(ENGINE / "venv/bin/python"), "-c", ENGINE_CHECK, str(config)], cwd=ENGINE, capture_output=True, text=True)
    if checked.returncode:
        raise SystemExit(f"NOT STARTED, Passivbot rejects the config:\n{checked.stdout[-1500:]}{checked.stderr[-1500:]}")
    print("keys, account and config are fine")
    if action == "check":
        return

    keys = {USER: {"exchange": "okx", "key": env["OKX_API_KEY"], "secret": env["OKX_API_SECRET"], "passphrase": env["OKX_API_PASSPHRASE"]}}
    limit_file.write_text(json.dumps({"first_order_usd": settings["size"]["first_order_usd"], "initial_qty_pct": settings["entry"]["initial_qty_pct"], "limit": limit}))
    private = lambda path, flags: os.open(path, flags, 0o600)
    with open(ENGINE / "api-keys.json", "w", opener=private) as f:
        json.dump(keys, f)
    codes = HERE / "broker-codes.json"
    codes.write_text(json.dumps({"okx": env.get("OKX_BROKER_TAG") or None}))
    os.chdir(ENGINE)
    os.execve(bot, [bot, "live", str(config)], {**os.environ, "PASSIVBOT_BROKER_CODES_PATH": str(codes)})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
