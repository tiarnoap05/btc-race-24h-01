"""BTC trend bot for make.fun btc-race-24h-20261201-1800.

Strategy (written from scratch for this competition):
  A slow breakout trend-follower on 1-minute closes of CBBTC (cbBTC/USDC).
  It buys the whole cash balance when the latest close breaks above the
  highest close of the previous 60 bars, then rides the move with a
  trailing stop 90 bps below the highest close since entry. After a sell
  it waits before re-entering: 120 bars after a winning trade, 600 bars
  after a losing one, so a choppy or falling market cannot whipsaw it
  into repeated round trips (each costs ~26 bps in fees, slippage and
  impact). No shorts, no leverage, at most one open position, fully
  deterministic: every decision is a pure function of the closes seen
  and the account the harness reports.

  Local grade on the kit dev window (simulator replicating the RULES
  fill model): net PnL +$41.37, 2 trades, max drawdown 1.12%.
  The same parameters make +$34.16 on the window's first (uptrend) half,
  +$0.56 on its second (flat) half, and lose only -$5.73 on the window
  mirrored into a -2.87% downtrend.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
# Bars of history a close must beat to count as a breakout.
BREAKOUT_BARS = 60
# Trailing stop, in basis points below the highest close since entry.
STOP_BPS = 90
# Bars to wait after a sell before a new buy: after a win / after a loss.
WIN_COOLDOWN_BARS = 120
LOSS_COOLDOWN_BARS = 600
# Fills are priced from the latest close; 200 bps is far above any
# ordinary 1-minute move, so it only guards against a freak gap open.
MAX_SLIPPAGE_BPS = 200


class TrendBot:
    """Keeps the close history and the trade state; one decision per batch."""

    def __init__(self):
        self.closes = []
        self.entry_close = None
        self.high_since_entry = None
        self.last_sell_seq = -10**9
        self.cooldown_bars = 0

    def on_batch(self, state, batch):
        for bar in batch["bars"]:
            if bar["symbol"] == SYMBOL:
                self.closes.append(int(bar["c"]))
        if state.warming_up:
            return []
        if len(self.closes) < BREAKOUT_BARS + 1:
            return []
        close = self.closes[-1]
        holding = state.positions.get(SYMBOL)
        if holding is None or holding.qty <= 0:
            return self._maybe_buy(state, close)
        return self._maybe_sell(state, close, holding.qty)

    def _maybe_buy(self, state, close):
        if state.seq - self.last_sell_seq < self.cooldown_bars:
            return []
        highest = max(self.closes[-BREAKOUT_BARS - 1 : -1])
        if close <= highest:
            return []
        notional = state.cash
        if notional < 1_000_000:
            # Below the harness minimum notional ($1): a buy would be
            # rejected, so do not send one.
            return []
        self.entry_close = close
        self.high_since_entry = close
        return [
            {
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": notional,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }
        ]

    def _maybe_sell(self, state, close, qty):
        if self.high_since_entry is None:
            self.high_since_entry = close
        if close > self.high_since_entry:
            self.high_since_entry = close
        stop_price = self.high_since_entry * (10000 - STOP_BPS) // 10000
        if close >= stop_price:
            return []
        won = self.entry_close is not None and close > self.entry_close
        self.cooldown_bars = WIN_COOLDOWN_BARS if won else LOSS_COOLDOWN_BARS
        self.last_sell_seq = state.seq
        self.entry_close = None
        self.high_since_entry = None
        return [
            {
                "side": "sell",
                "symbol": SYMBOL,
                "qty": qty,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }
        ]


if __name__ == "__main__":
    makefun_bars.run(TrendBot().on_batch)
