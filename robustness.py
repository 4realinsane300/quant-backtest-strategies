"""Is a result a skill or a lucky parameter?

    python robustness.py path/to/bars.csv

1) Sweeps a wide, round-number grid and reports how many settings make money,
   not just the best one.
2) Splits the data in time and shows each half on its own.
"""
import sys, itertools
import numpy as np
import pandas as pd
from backtest import load_csv, run, metrics
import strategies
from strategies import library as L

df = load_csv(sys.argv[1])
GRIDS = {
    "sma_trend":   [{"n": n} for n in (20, 50, 75, 100, 150, 200)],
    "ts_momentum": [{"lookback": n} for n in (30, 60, 90, 120, 180)],
    "donchian":    [{"n": n, "exit_n": m} for n, m in itertools.product((20, 55, 100), (10, 20, 50)) if m < n],
}
print(f"{'strategy':14} {'settings':>8} {'profitable':>10} {'median ret':>11} {'worst':>8} {'best':>8}")
for name, grid in GRIDS.items():
    fn = getattr(L, name)
    rets = np.array([metrics(run(df, fn(df, **g)))["total_return"] for g in grid])
    print(f"{name:14} {len(grid):>8} {int((rets > 0).sum()):>7}/{len(grid):<2} "
          f"{np.median(rets)*100:>10.1f}% {rets.min()*100:>7.1f}% {rets.max()*100:>7.1f}%")

cut = int(len(df) * 0.6)
parts = {"first 60%": df.iloc[:cut], "last 40%": df.iloc[cut:]}
print("\nsame default settings, two time slices (total return):")
for name, fn in strategies.STRATEGIES.items():
    cells = []
    for part in parts.values():
        cells.append(f"{metrics(run(part, fn(part)))['total_return']*100:>7.1f}%")
    print(f"  {name:20} " + "  ".join(cells))
print("  " + " " * 20 + "  ".join(f"{k:>8}" for k in parts))
print("\nIf the sign flips between slices, do not trust the edge.")
