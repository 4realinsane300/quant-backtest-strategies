"""Try every strategy at MANY settings and count honestly how often it works.

    python sweep.py data/bars.csv [--fee 10] [--slip 5] [--json out.json]

One lucky setting proves nothing. This runs a wide grid of round-number
settings for every strategy and reports, per strategy and in total:
how many settings made money, how many beat holding, the median and the worst.
Backtest on past data. Not a forecast. Not financial advice.
"""
import argparse, itertools, json
import numpy as np
import pandas as pd
from backtest import load_csv, run, metrics, buy_and_hold, infer_ppy
from strategies import STRATEGIES


def P(**kw):
    keys = list(kw)
    return [dict(zip(keys, v)) for v in itertools.product(*kw.values())]


GRIDS = {
    "sma_trend": P(n=(10, 20, 30, 50, 75, 100, 150, 200, 250)),
    "dual_ma": [g for g in P(fast=(5, 10, 20, 30, 50), slow=(50, 100, 150, 200, 250)) if g["fast"] < g["slow"]],
    "donchian": [g for g in P(n=(20, 40, 55, 100, 150), exit_n=(10, 20, 30, 50)) if g["exit_n"] < g["n"]],
    "ts_momentum": P(lookback=(20, 30, 60, 90, 120, 180, 250)),
    "rsi_reversion": P(n=(2, 7, 14), buy_below=(20, 30, 40), exit_above=(50, 70)),
    "bollinger_reversion": P(n=(10, 20, 50), k=(1.5, 2.0, 2.5, 3.0)),
    "vol_target_trend": P(n=(50, 100, 200), target=(0.2, 0.4, 0.6)),
    "trend_with_stop": P(n=(50, 100, 200), atr_mult=(2.0, 3.0, 4.0)),
    "ema_cross": [g for g in P(fast=(5, 12, 20, 50), slow=(26, 50, 100, 200)) if g["fast"] < g["slow"]],
    "macd": P(fast=(8, 12, 16), slow=(21, 26, 35), signal=(5, 9, 13)),
    "triple_ma": P(a=(5, 10, 20), b=(30, 50, 100), c_=(150, 200, 300)),
    "ma_slope": P(n=(50, 100, 200), k=(5, 10, 20)),
    "supertrend": P(n=(7, 10, 14, 20), mult=(2.0, 3.0, 4.0)),
    "adx_trend": P(n=(10, 14, 20), threshold=(20, 25, 30)),
    "aroon": P(n=(14, 25, 50), level=(50, 70, 90)),
    "keltner_breakout": P(n=(10, 20, 50), mult=(1.5, 2.0, 3.0)),
    "bollinger_breakout": P(n=(10, 20, 50), k=(1.5, 2.0, 2.5, 3.0)),
    "vol_expansion": P(n=(10, 14, 20), mult=(1.0, 1.5, 2.0), exit_n=(5, 10, 20)),
    "momentum_skip": [g for g in P(lookback=(60, 120, 180, 250), skip=(5, 10, 20, 30)) if g["skip"] < g["lookback"]],
    "high_proximity": P(n=(50, 100, 200), pct=(0.02, 0.05, 0.10)),
    "rsi_trend": [dict(n=n, up=u, down=d) for n in (7, 14, 21) for u, d in ((55, 45), (60, 40), (52, 48))],
    "rsi2_dip": P(n=(2, 3), buy_below=(5, 10, 15), trend_n=(100, 200), exit_n=(5, 10)),
    "stochastic_reversion": P(n=(5, 14, 21), buy_below=(10, 20, 30), exit_above=(50, 70)),
    "cci_reversion": P(n=(14, 20, 40), buy_below=(-150, -100, -50), exit_above=(0, 100)),
    "ibs_reversion": P(buy_below=(0.1, 0.2, 0.3), exit_above=(0.6, 0.7, 0.8)),
    "trend_low_vol": P(n=(50, 100, 200), vol_n=(10, 20, 50)),
    "turn_of_month": [{}],
    "sell_in_may": [{}],
}
assert set(GRIDS) == set(STRATEGIES), set(STRATEGIES) ^ set(GRIDS)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--fee", type=float, default=10.0)
    ap.add_argument("--slip", type=float, default=5.0)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()

    df = load_csv(a.csv)
    ppy = infer_ppy(df.index)
    hold = metrics(buy_and_hold(df, a.fee, a.slip), ppy)["total_return"]
    rows, allr = [], []
    for name, grid in GRIDS.items():
        fn = STRATEGIES[name]
        rets = np.array([metrics(run(df, fn(df, **g), a.fee, a.slip), ppy)["total_return"] for g in grid])
        allr.extend(rets)
        rows.append({"strategy": name, "settings": len(grid),
                     "profitable": f"{int((rets > 0).sum())}/{len(grid)}",
                     "beat_hold": f"{int((rets > hold).sum())}/{len(grid)}",
                     "median": f"{np.median(rets)*100:.1f}%",
                     "worst": f"{rets.min()*100:.1f}%", "best": f"{rets.max()*100:.1f}%",
                     "_med": np.median(rets)})
    t = pd.DataFrame(rows).sort_values("_med", ascending=False).drop(columns="_med")
    allr = np.array(allr)
    print(f"bars: {len(df)}  {df.index[0].date()} -> {df.index[-1].date()}  "
          f"fee {a.fee}bp + slip {a.slip}bp per side  ({ppy} bars/year)")
    print(f"buy and hold on the same data: {hold*100:.1f}%\n")
    print(t.to_string(index=False))
    print(f"\nTOTAL: {len(allr)} backtests across {len(GRIDS)} strategies")
    print(f"  made money:   {int((allr > 0).sum())}/{len(allr)} ({(allr > 0).mean()*100:.0f}%)")
    print(f"  beat holding: {int((allr > hold).sum())}/{len(allr)} ({(allr > hold).mean()*100:.0f}%)")
    print(f"  median {np.median(allr)*100:.1f}%  worst {allr.min()*100:.1f}%  best {allr.max()*100:.1f}%")
    print("If holding lost money, beating it is not the same as making money. Check both.")
    print("BACKTEST ON PAST DATA. Not a forecast. Not financial advice.")
    if a.json:
        json.dump({"bars": len(df), "hold": hold, "total_backtests": int(len(allr)),
                   "profitable": int((allr > 0).sum()), "beat_hold": int((allr > hold).sum()),
                   "median": float(np.median(allr)), "worst": float(allr.min()), "best": float(allr.max())},
                  open(a.json, "w"))
