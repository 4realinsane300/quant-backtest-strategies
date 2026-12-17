---
name: position-sizing
description: Turn an edge estimate into a bet size without risking ruin.
---

# Position Sizing

## Tools
- Fixed fractional: risk a set % of equity per trade, using the stop distance.
- Kelly fraction: f = edge / variance. Never use full Kelly. Use a quarter or less.
## Steps
1. Estimate edge and variance from out-of-sample trades only.
2. Cap any single position and total exposure.
3. Show the size under a bad estimate (halve the edge) to see how fragile it is.
## Pitfalls
- Kelly on an overestimated edge is how accounts die.
