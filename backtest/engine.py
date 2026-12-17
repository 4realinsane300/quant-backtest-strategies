"""Tiny vectorised backtest engine.

Rules that make the numbers honest:
  * A signal computed on bar t is traded on bar t+1 (no lookahead).
  * Every change of position pays fees + slippage.
  * Every result is reported next to simply holding the asset.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

# Bars per year, used only to annualise return, volatility and Sharpe.
# Crypto trades every day (365). Stocks, ETFs and futures trade on weekdays (~252).
PRESETS = {"crypto": 365, "stocks": 252, "etf": 252, "futures": 252, "fx": 260}


def infer_ppy(index) -> int:
    """365 if the data has weekend bars (a 24/7 market), else 252."""
    idx = pd.DatetimeIndex(index)
    return 365 if (idx.dayofweek >= 5).any() else 252


def load_csv(path: str) -> pd.DataFrame:
    """Read daily OHLC bars for ANY asset: stocks, ETFs, FX, futures, crypto.

    Accepted layouts:
      * no header, 5 columns: timestamp,open,high,low,close
      * a header with names (Yahoo, Stooq, Binance-style exports work):
        Date,Open,High,Low,Close[,Adj Close][,Volume]
    timestamp may be unix seconds or a date string. If an "Adj Close" column is
    present (splits and dividends), all prices are scaled by Adj Close / Close.
    """
    raw = pd.read_csv(path, header=None)
    first = str(raw.iloc[0, 0])
    has_header = not first.replace(".", "").isdigit() and not _is_date(first)
    if has_header:
        raw = pd.read_csv(path)
        cols = {str(c).strip().lower().replace("_", " "): c for c in raw.columns}
        pick = lambda *names: next(cols[n] for n in names if n in cols)
        d = pick("date", "datetime", "timestamp", "time", "ts")
        df = pd.DataFrame({"ts": raw[d], "open": raw[pick("open")], "high": raw[pick("high")],
                           "low": raw[pick("low")], "close": raw[pick("close")]})
        if "adj close" in cols:
            k = raw[cols["adj close"]] / raw[cols["close"]]
            for c in ("open", "high", "low", "close"):
                df[c] = df[c] * k
        raw = df
    else:
        raw = raw.iloc[:, :5]
        raw.columns = ["ts", "open", "high", "low", "close"]
    if pd.api.types.is_numeric_dtype(raw["ts"]):
        raw["date"] = pd.to_datetime(raw["ts"], unit="s")
    else:
        raw["date"] = pd.to_datetime(raw["ts"])
    df = raw.drop(columns="ts").set_index("date").sort_index()
    df = df[~df.index.duplicated()].astype(float).dropna()
    return df


def _is_date(s: str) -> bool:
    try:
        pd.to_datetime(s)
        return True
    except Exception:
        return False


def run(df: pd.DataFrame, position: pd.Series, fee_bps: float = 10.0,
        slip_bps: float = 5.0) -> pd.DataFrame:
    """position: target exposure in [-1, 1] decided at the CLOSE of each bar.
    Returns a frame with ret (net strategy return) and equity (starts at 1.0)."""
    pos = position.reindex(df.index).fillna(0.0).clip(-1, 1)
    held = pos.shift(1).fillna(0.0)               # trade on the next bar
    asset_ret = df["close"].pct_change().fillna(0.0)
    turnover = held.diff().abs().fillna(held.abs())
    cost = turnover * (fee_bps + slip_bps) / 1e4
    ret = held * asset_ret - cost
    out = pd.DataFrame({"ret": ret, "held": held, "turnover": turnover})
    out["equity"] = (1.0 + ret).cumprod()
    return out


def buy_and_hold(df: pd.DataFrame, fee_bps: float = 10.0, slip_bps: float = 5.0):
    return run(df, pd.Series(1.0, index=df.index), fee_bps, slip_bps)


def metrics(res: pd.DataFrame, periods: int | None = None) -> dict:
    periods = periods or infer_ppy(res.index)
    r = res["ret"]
    eq = res["equity"]
    years = max(len(r) / periods, 1e-9)
    total = eq.iloc[-1] - 1.0
    cagr = eq.iloc[-1] ** (1 / years) - 1.0 if eq.iloc[-1] > 0 else -1.0
    vol = r.std(ddof=0) * np.sqrt(periods)
    sharpe = (r.mean() * periods) / vol if vol > 0 else 0.0
    dd = eq / eq.cummax() - 1.0
    changes = (res["held"].diff().fillna(res["held"]) != 0)
    return {
        "total_return": float(total),
        "cagr": float(cagr),
        "vol": float(vol),
        "sharpe": float(sharpe),
        "max_drawdown": float(dd.min()),
        "calmar": float(cagr / abs(dd.min())) if dd.min() < 0 else 0.0,
        "exposure": float((res["held"].abs() > 0).mean()),
        "trades": int(changes.sum()),
    }
