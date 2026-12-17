"""Same strategies, many assets, one table.

    python compare.py data/spy.csv data/eurusd.csv data/btc.csv [--fee 10] [--slip 5]

For every file: what holding did, and how many of the strategies made money
and beat holding. One asset proves little; many assets show whether a rule
is general or a fluke of one chart. Backtest on past data. Not financial advice.
"""
import argparse, os
import pandas as pd
from backtest import load_csv, run, metrics, buy_and_hold, infer_ppy
from strategies import STRATEGIES

ap = argparse.ArgumentParser()
ap.add_argument("csv", nargs="+")
ap.add_argument("--fee", type=float, default=10.0)
ap.add_argument("--slip", type=float, default=5.0)
a = ap.parse_args()

rows = []
for path in a.csv:
    df = load_csv(path)
    ppy = infer_ppy(df.index)
    bh = metrics(buy_and_hold(df, a.fee, a.slip), ppy)["total_return"]
    res = {n: metrics(run(df, fn(df), a.fee, a.slip), ppy) for n, fn in STRATEGIES.items()}
    rets = {n: m["total_return"] for n, m in res.items()}
    best = max(rets, key=rets.get)
    rows.append({
        "asset": os.path.splitext(os.path.basename(path))[0],
        "bars": len(df),
        "period": f"{df.index[0].date()}..{df.index[-1].date()}",
        "hold": f"{bh*100:.1f}%",
        "profitable": f"{sum(v > 0 for v in rets.values())}/{len(rets)}",
        "beat_hold": f"{sum(v > bh for v in rets.values())}/{len(rets)}",
        "median": f"{pd.Series(rets).median()*100:.1f}%",
        "worst": f"{min(rets.values())*100:.1f}%",
        "best": f"{best} {rets[best]*100:.1f}%",
    })
print(pd.DataFrame(rows).to_string(index=False))
print(f"\nfee {a.fee}bp + slip {a.slip}bp per side. 'best' is shown for honesty, never pick it as the winner.")
print("BACKTEST ON PAST DATA. Not a forecast. Not financial advice.")
