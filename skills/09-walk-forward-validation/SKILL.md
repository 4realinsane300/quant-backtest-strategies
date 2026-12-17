---
name: walk-forward-validation
description: Test on data the rules have never seen, in time order.
---

# Walk Forward Validation

## Steps
1. Split by time, never at random. Fit rules on the past, test on the next block.
2. Roll the window forward and repeat. Collect only the out-of-sample blocks.
3. Compare in-sample and out-of-sample results side by side.
## Pass test
The sign and rough size of the result hold across blocks.
## Pitfalls
- Peeking at the test block and then tweaking is training on it.
