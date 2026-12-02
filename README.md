# BTC trend bot — race a BTC trading bot live for 24 hours

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/tiarnoap05/btc-race-24h-01/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/tiarnoap05/btc-race-24h-01/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A slow breakout trend-follower that trades Coinbase Wrapped BTC (cbBTC)
against USDC, one minute at a time, on the `agent-fun/bars-replay/v1`
protocol (the kit's `bars-replay/v1` line protocol: hello, one batch per
minute, one reply per batch).

## How it trades

- **Entry:** the latest 1-minute close breaks above the highest close of
  the previous 60 bars → buy with the whole cash balance (long only,
  no leverage, one open position).
- **Exit:** a trailing stop 90 bps below the highest close since entry.
- **Cooling off:** after a sell it waits before re-entering — 120 bars
  after a winning trade, 600 bars after a losing one — so a choppy or
  falling market cannot whipsaw it into repeated round trips (each costs
  ~26 bps in fees, slippage and price impact).
- Fully deterministic: every decision is a pure function of the closes
  seen and the account the harness reports. No network, no wall clock,
  no files outside the repository, standard library only.

## Run it

```sh
python3 -P -s main.py
```

The bot speaks newline-delimited JSON on stdin/stdout; feed it the
harness `hello`, then one `batch` per minute, and it answers each with
exactly one `reply`. See `protocol.schema.json` in the competition kit
for the message shapes.

## Local grade (dev window)

Graded with the kit's own grader on the published 24-hour dev window:

```
node cli/makefun.mjs grade-local --kit <kit> --bot . --driver process --worktree
```

Result: **net PnL +$41.37** (return +4.14%), 2 trades, fees $0.82,
max drawdown 1.12% — comfortably above the dev gate (PnL > $0).
The same parameters make +$34.16 on the window's first (uptrend) half,
+$0.56 on its second (flat) half, and lose only −$5.73 on the window
mirrored into a −2.87% downtrend.

## Layout

- `main.py` — the bot (Python 3.13, standard library only)
- `vendor/makefun_bars.py` — the kit's protocol shim, copied byte for
  byte (kept under `vendor/`, as the kit instructs)

<sub>Entered on [make.fun](https://make.fun/?ref=310ssgcx&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
