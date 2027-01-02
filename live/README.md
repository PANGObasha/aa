# Cold Process copy for OKX (live, real money)

Runs [Passivbot](https://github.com/enarjord/passivbot) v8.2.1 with the settings recovered from wallet `0xc3b1...4b11`.
There is no paper mode: "3 START" trades real money.

## Before you start
1. **VPS:** Ubuntu 22.04 or newer, 2 GB of memory or more (4 GB makes the install safer).
2. **OKX sub-account used only by this bot.** The bot manages every futures position on its account. Put USDT in its trading account.
3. In that sub-account: account mode **Futures**, position mode **Hedge**.
4. **API key** for the sub-account with **Read and Trade only**, never Withdraw, limited to the VPS address.

## Install and run in VS Code
1. Install the "Remote - SSH" extension, connect to the VPS, drag the ZIP into your home folder, then in the terminal: `sudo apt-get install -y unzip && unzip cold-okx.zip`
2. Open the folder `cold-okx` with File > Open Folder.
3. Terminal > Run Task > **1 Install (once)**. It takes several minutes.
4. Put your keys in `.env`. If you cannot see it, run `cp .env.example .env && chmod 600 .env`. Never send this file to anyone.
5. In `config.toml` set `first_order_usd`.
6. Run Task > **2 Check**. It places no orders. Read every WARNING.
7. Run Task > **3 START live trading**. It keeps running after you close VS Code and after a reboot.

**5 STOP** stops the bot only. The open position and its orders stay on OKX, so close them there if you want out.
After changing `config.toml`, run "2 Check" and "3 START" again.

## Choosing first_order_usd
A full ladder is about 103 times the first order, in one coin. His proportion is a full ladder of 1.248 times the account:

| Account | First order at his proportion | Full position |
|---|---|---|
| $500 | $6.03 | $624 |
| $1,000 | $12.07 | $1,248 |
| $2,000 | $24.13 | $2,496 |

While the bot runs, all sizes follow your balance, as his do: bigger after profits, smaller after losses. A restart keeps the same
proportion. Changing `first_order_usd` sets a new one from your balance at that moment. To set it again with the same dollar
amount, for example after a deposit, delete `position-limit.json` while no position is open.

A smaller first order is safer. Coins whose smallest OKX order is bigger than your first order are skipped. On 2 January 2027
the largest were ZEC $9.12, HYPE $6.83, UNI $4.47 and SKY $4.29.
So $6 skips ZEC (12% of his profit) and HYPE. Whole-contract rounding also moves small orders: at $6, UNI becomes $4.47 and AERO $7.39.

## What he does
- **Coin:** long only, one coin at a time: the one on his list that moved the most in the last 2 hours.
- **Entry:** a limit buy no higher than 2.17% above the lowest of his moving averages.
- **Adding:** a ladder of buys below the average price, each 1.33 times the position. Steps widen with volatility and size.
- **Exit:** a limit sell at +1.35%, falling towards +0.46% as the position grows. Above 60% of the limit it waits for a rise and a pullback instead.
- **Loss cut:** only when about 90% full and after a bounce 2% above the averages: sells 42% of the limit.
- **Leverage:** 4x cross.

## Where this differs from him
- OKX candles differ from Hyperliquid's. In tests the most volatile coin was a different one 18% to 48% of the time, so trades will not match his one by one.
- He runs an older Passivbot (v7.9.1 or older). v8.2.1 uses the same formulas, except that his version sometimes enlarged the last ladder order.
- His version placed the first order only when price was within 0.2% of it. This one leaves it waiting.
- He sometimes had two coins open for a short time, each with half the limit. This one holds one coin.
- Some of his big closes look manual. The bot cannot copy those.
- Values marked "weak" in `config.toml` are known only as a range.

## Risk
There is no normal stop loss. He won 99% of 1,945 trades, but the 14 that used the most of his limit lost about $16,700 together after fees,
and his account was down 22% in December. Our simulation of these rules on OKX's 15 most traded coins, which are not his coin list:

| Size | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| His proportion ($6 per $500), before funding | +75% | +42% | +179% | **-100%** | -6% (down 79% on the way) |
| $10 per $500 | +117% | **-100%** | +399% | **-100%** | **-100%** |

Use only money you can lose completely.
