---
name: data-hygiene
description: Check bars before any test: gaps, duplicates, splits, timezone, survivorship.
---

# Data Hygiene

Use before every backtest.
## Steps
1. Load the bars and print first/last date, bar count, and the spacing between timestamps.
2. Flag duplicate timestamps, missing bars, zero or negative prices, and bars where high < low.
3. Check that all series share one timezone and one bar size.
4. For stocks, confirm prices are adjusted for splits and dividends. For any universe, say whether delisted names are included (survivorship).
5. Write down the source and download date of the file.
## Output
A short data note: range, bars, problems found, what you fixed, what you could not fix.
## Pitfalls
- Never fill gaps with invented values. Drop the bar or stop and report.
- A clean-looking chart is not a clean file.
