# Wallet Research Implementation Plan

> **For agentic workers:** execute natively with superpowers:executing-plans.

**Goal:** find consistently profitable Hyperliquid wallets, backtest them on OKX, then reverse-engineer their method.
**Architecture:** stdlib Python tools in `research/`; team A and team B are Claude Code agents in `.claude/agents/` that communicate through `research/claims/`.
**Spec:** `docs/superpowers/specs/2027-01-01-wallet-research-design.md`

## Global Constraints
- Read-only public APIs. No real orders, no OKX keys. Python stdlib only.
- History ≥180 days; total PnL > 0; mean and last-6-month monthly return ≥4% (no ceiling); crypto only; max drawdown ≤30%; no month >50% of total profit.
- HFT out: median holding time ≥180 s.
- Capital $500, base order $10 notional.

## Review Focus
- Deposits/withdrawals between history points must not count as return.
- Zero or tiny account value must not divide into huge returns (skip the interval).
- History sampled every ~2 weeks hides drawdown: report says so.
- Open losing positions: skeptic checks current positions.
- API rate limit (HTTP 429): wait and retry.

### Task 1: Screener (phase 1)
**Files:** `research/hl.py`, `research/metrics.py`, `research/screen.py`, `research/test_metrics.py`
**Interfaces:** `metrics.stats(account_history, pnl_history) -> dict|None` (keys `days, monthly, max_dd, top_month_share, total_pnl`; inputs are API `[ms, "value"]` pairs); `metrics.passes(s) -> bool`; `metrics.median_hold_s(fills) -> float|None`; `hl.info(body)`, `hl.get(url)`.
- [ ] Failing tests, implement, `python3 research/test_metrics.py` prints `ok`.
- [ ] Run `python3 research/screen.py`; writes `research/data/shortlist.json`. Commit.

### Task 2: Teams
**Files:** `.claude/agents/{collector,screener,backtester,reverse-engineer,skeptic,auditor,challenger}.md`, `research/claims/README.md`
- [ ] Write agents and the claim protocol. Commit.
- [ ] Run `skeptic` on the shortlist; claims in `research/claims/`.

### Task 3: OKX backtest (phase 2)
**Files:** `research/backtest.py`, `research/test_backtest.py`
**Interfaces:** `backtest.run(fills, candles, mode: "taker"|"maker", base_usd=10, capital=500) -> dict` (`pnl, max_dd, skipped_share`). Maker fills only if price trades through. Order size = wallet size / wallet median order × base_usd. Fees and funding included.
- [ ] Tests for: trade-through rule, fees, missing OKX instrument counted in `skipped_share`.
- [ ] `auditor` reviews. Gate: maker pnl > 0 and max_dd ≤30%.

### Task 4: Live recorder (phase 3), needs an always-on host (ask user then)
`research/record.py`: poll wallet open orders, record L2 book and trades, append JSONL.

### Task 5: Reverse engineering (phase 4)
`research/features.py` with `reverse-engineer` / `challenger`; rules accepted only if they hold on unseen days.
