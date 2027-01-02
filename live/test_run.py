"""python3 test_run.py : checks the config building and the account checks. No network, no keys."""
import tomllib

import run

S = tomllib.loads((run.HERE / "config.toml").read_text())
S["size"]["first_order_usd"] = 6.0
base = {"bot": {"long": {"hsl": {"enabled": True, "red_threshold": 0.2}, "strategy": {"other": 1}}, "short": {}}, "live": {"kept": 1}}
S["coin"] = {"zec": {"size_factor": 0.5, "leverage": 3, "exit": {"grid_markup_start": 0.02}}}
limit = run.position_limit(S, 500.0, {})
c = run.build_config(S, base, limit)
long = c["bot"]["long"]

# first order = balance x limit x initial_qty_pct, exactly the dollars asked for
assert abs(500 * long["risk"]["total_wallet_exposure_limit"] * S["entry"]["initial_qty_pct"] - 6.0) < 1e-9
assert c["bot"]["short"]["risk"]["total_wallet_exposure_limit"] == 0 and c["live"]["approved_coins"]["short"] == []
assert c["live"]["kept"] == 1 and long["hsl"] == {"enabled": False, "red_threshold": 0.2} and list(long["strategy"]) == ["trailing_grid_v7"]
assert "OP" not in c["live"]["approved_coins"]["long"] and "ZEC" in c["live"]["approved_coins"]["long"]
zec = c["coin_overrides"]["ZEC"]
assert abs(zec["bot"]["long"]["wallet_exposure_limit"] * 2 - long["risk"]["total_wallet_exposure_limit"]) < 1e-9 and zec["live"] == {"leverage": 3}

good = {"perm": "read_only,trade", "acctLv": "2", "posMode": "long_short_mode"}
assert run.account_problems(good, 500.0, limit, [], S) == ([], [])
bad = {"perm": "read_only,withdraw", "acctLv": "1", "posMode": "net_mode"}
stop, warn = run.account_problems(bad, 500.0, limit, [{"instId": "BTC-USDT-SWAP", "pos": "1"}], S)
assert len(stop) == 3 and len(warn) == 2, (stop, warn)
# a restart after a loss keeps the limit; a new first_order_usd makes a new one
saved = {"first_order_usd": 6.0, "initial_qty_pct": S["entry"]["initial_qty_pct"], "limit": limit}
assert run.position_limit(S, 400.0, saved) == limit
S["size"]["first_order_usd"] = 20.0  # about 4x the account: cannot fit in 4x leverage
stop, warn = run.account_problems(good, 500.0, run.position_limit(S, 500.0, saved), [], S)
assert len(stop) == 1 and len(warn) == 1
S["size"]["first_order_usd"] = 0
env = run.HERE / "test.env"
env.write_text("# note\nA='x y'\nB=ends\"\nC=a=b\n")
assert run.read_env(env) == {"A": "x y", "B": 'ends"', "C": "a=b"}
env.unlink()
try:
    run.position_limit(S, 500.0, saved)
except SystemExit:
    print("ok")
else:
    raise AssertionError("started without a first order size")
