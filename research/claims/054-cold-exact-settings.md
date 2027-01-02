# 054: exact Passivbot settings of Cold Process (0xc3b1...4b11)

Team A (three engineers), checked by the lead and by Team B's auditor. Replaces the estimated values of claim 051. Package: `live/`.

| Part | Test against his real orders | Lead rerun | Auditor, own code |
|---|---|---|---|
| Entry ladder (price, size and type) | 952 / 998 | 954 / 998 | 920 / 980 (1 tick, 0.1% size) |
| Take-profit price | 2,020 / 2,041 | 2,020 / 2,041 | 1,990 / 2,075 |
| First order size | 46 / 50 exact lot | - | 50 / 50 |
| Loss-cut trigger | 11 / 11 with averages 300/360, 10 / 11 with 204/521 | same | size only |
| Coin choice | 17 / 20 (30 Dec to 2 Jan), 72% since 26 Nov, 48% Jun to Nov | 17 / 20 | not tested |

Values with their confidence are in `live/config.toml`. Ranges only: trailing entry and exit, loss-cut threshold (0.871-0.917),
loss allowance (at least 0.111). Not visible: volume filter, minimum coin age, lookback.

- He runs v7.9.1 or older. Order type 0006 was still placed in late December and was removed in v7.10.
- OKX and Hyperliquid candles pick a different top coin 18% to 48% of the time (`e3/okx2.py`), so copies diverge.
- The audit first rejected the package: no start because of Passivbot's source stamp, the limit was reset at each restart, systemd could stay down,
  and the README gave the $10 simulation as his size. All fixed in `live/`; the fixes were not re-audited.
- Passivbot was not installed or run in this environment. The first full run happens on the user's VPS.
- Profitability is not claimed. Claim 052 still holds: at his size the simulation lost everything in 2025.

Scripts: `research/archive/cold_exact/` (paths point to the session's scratch folder).
