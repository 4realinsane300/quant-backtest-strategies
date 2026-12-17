"""Run every strategy on your own OHLC csv and print an honest table.

    python run_all.py path/to/bars.csv [--fee 10] [--slip 5] [--json out.json]

Works on any asset with daily OHLC bars: stocks, ETFs, FX, futures, crypto.
csv: timestamp,open,high,low,close (header optional), or a Yahoo/Stooq export
with Date,Open,High,Low,Close[,Adj Close][,Volume].
Bars per year is detected (365 with weekend bars, else 252); override with --ppy.
Set --fee and --slip to what your own market really costs.
"""
import argparse, json, sys
import pandas as pd
from backtest import load_csv, run, metrics, buy_and_hold, infer_ppy
from strategies import STRATEGIES

ap = argparse.ArgumentParser()
ap.add_argument("csv")
ap.add_argument("--fee", type=float, default=10.0, help="fee per side, bps")
ap.add_argument("--slip", type=float, default=5.0, help="slippage per side, bps")
ap.add_argument("--ppy", type=int, default=None, help="bars per year (default: auto)")
ap.add_argument("--json", default=None)
a = ap.parse_args()

df = load_csv(a.csv)
bh = buy_and_hold(df, a.fee, a.slip)
ppy = a.ppy or infer_ppy(df.index)
rows = {"buy_and_hold": metrics(bh, ppy)}
curves = {"buy_and_hold": bh["equity"]}
for name, fn in STRATEGIES.items():
    res = run(df, fn(df), a.fee, a.slip)
    rows[name] = metrics(res, ppy)
    curves[name] = res["equity"]

t = pd.DataFrame(rows).T
t["vs_hold_pts"] = (t["total_return"] - rows["buy_and_hold"]["total_return"]) * 100
t["profitable"] = t["total_return"] > 0
fmt = t.copy()
for c in ["total_return", "cagr", "vol", "max_drawdown", "exposure"]:
    fmt[c] = (fmt[c] * 100).round(1).astype(str) + "%"
fmt["vs_hold_pts"] = t["vs_hold_pts"].round(1).map("{:+.1f}".format)
fmt["sharpe"] = fmt["sharpe"].round(2)
fmt["calmar"] = fmt["calmar"].round(2)
fmt["trades"] = fmt["trades"].astype(int)
print(f"bars: {len(df)}  {df.index[0].date()} -> {df.index[-1].date()}  "
      f"fee {a.fee}bp + slip {a.slip}bp per side  ({ppy} bars/year)")
print(fmt[["total_return", "cagr", "sharpe", "max_drawdown", "exposure", "trades", "vs_hold_pts", "profitable"]]
      .to_string())
print("\nvs_hold_pts = total return minus buy_and_hold, in percentage points.")
print("If holding lost money, sitting in cash already beats it: check `profitable` too.")
print("BACKTEST ON PAST DATA. Not a forecast. Not financial advice.")
if a.json:
    out = {"meta": {"bars": len(df), "start": str(df.index[0].date()),
                    "end": str(df.index[-1].date()), "fee_bps": a.fee, "slip_bps": a.slip},
           "metrics": rows,
           "equity": {k: [round(float(x), 6) for x in v.values] for k, v in curves.items()},
           "dates": [str(d.date()) for d in df.index],
           "close": [float(x) for x in df["close"].values]}
    json.dump(out, open(a.json, "w"))
