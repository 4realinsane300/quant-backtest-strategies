---
name: trend-following
description: Rules that hold an asset while it trends and step aside when it does not.
---

# Trend Following

Use when the question is "should I be in the market right now".
## Rules to build
- Price above its n-bar average (try 50, 100, 200).
- Fast average above slow average.
- Breakout of an n-bar high with a shorter exit low (Donchian).
## Steps
1. Implement with a signal at the close and a trade on the next bar.
2. Sweep a wide round-number grid, not one value.
3. Report how many settings made money, the median, and the worst.
## Pitfalls
- Trend rules lose small and often in ranges. Count the trades and the cost.
- A rule that only works at one setting is a coincidence.
