---
name: paper-trading-loop
description: Run signals forward on live prices with fake money before anything else.
---

# Paper Trading Loop

## Steps
1. Each bar: load new data, validate it, compute signals, apply risk limits.
2. Record the hypothetical order, the assumed fill and costs. No real orders, no exchange keys.
3. Compare paper results with the backtest after 30+ trades or 3 months, whichever is longer.
4. Stop and review if live paper results diverge from the backtest.
## Pitfalls
- Paper fills are kinder than real ones. Add slippage and a delay.
