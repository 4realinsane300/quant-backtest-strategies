---
name: costs-and-slippage
description: Charge fees, spread and slippage on every trade, or the result is fiction.
---

# Costs And Slippage

## Model
cost per trade = (fee_bps + slippage_bps) / 10000 * traded notional.
## Steps
1. Start with the venue's real fee tier. Use 5-10 bps slippage for liquid majors, more for thin markets.
2. Re-run at double the costs. If the edge disappears, it was thin.
3. Report net return, gross return, and the cost drag in points.
## Pitfalls
- High-turnover rules die first. Count trades per year next to returns.
