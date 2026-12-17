---
name: volatility-targeting
description: Scale exposure so portfolio risk stays near a chosen level.
---

# Volatility Targeting

## Formula
size = target_vol / realised_vol, capped at a maximum leverage (use 1.0 unless told otherwise).
## Steps
1. Compute realised volatility from a rolling window (20 bars) in annual terms.
2. Size down when volatility rises, size up (up to the cap) when it falls.
3. Rebalance only when size moves by a set band to keep costs down.
## Pitfalls
- Volatility is estimated from the past. A shock can arrive before the window reacts.
- If the cap is 1.0 and volatility is usually below target, this changes little. Say so.
