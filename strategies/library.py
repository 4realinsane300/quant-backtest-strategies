"""Eight classic rule-based strategies. Each function returns a target
position (0..1 long-only, or -1..1) decided at the close of every bar.
Defaults are round, textbook numbers on purpose: no tuning on your data."""
from __future__ import annotations
import numpy as np
import pandas as pd
from backtest.engine import infer_ppy


def sma_trend(df, n=100):
    """Long while close is above its n-bar average."""
    c = df["close"]
    return (c > c.rolling(n).mean()).astype(float)


def dual_ma(df, fast=20, slow=100):
    """Long while the fast average is above the slow one."""
    c = df["close"]
    return (c.rolling(fast).mean() > c.rolling(slow).mean()).astype(float)


def donchian(df, n=55, exit_n=20):
    """Enter on an n-bar high, exit on an exit_n-bar low (turtle style)."""
    c, h, l = df["close"], df["high"], df["low"]
    up = h.rolling(n).max().shift(1)
    dn = l.rolling(exit_n).min().shift(1)
    pos, cur = [], 0.0
    for ci, u, d in zip(c.values, up.values, dn.values):
        if cur == 0.0 and not np.isnan(u) and ci > u:
            cur = 1.0
        elif cur == 1.0 and not np.isnan(d) and ci < d:
            cur = 0.0
        pos.append(cur)
    return pd.Series(pos, index=df.index)


def ts_momentum(df, lookback=90):
    """Long when the return over `lookback` bars is positive."""
    return (df["close"].pct_change(lookback) > 0).astype(float)


def rsi_reversion(df, n=14, buy_below=30, exit_above=50):
    """Buy oversold, exit when RSI recovers to the middle."""
    d = df["close"].diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rsi = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    pos, cur = [], 0.0
    for v in rsi.values:
        if np.isnan(v):
            pos.append(0.0)
            continue
        if cur == 0.0 and v < buy_below:
            cur = 1.0
        elif cur == 1.0 and v > exit_above:
            cur = 0.0
        pos.append(cur)
    return pd.Series(pos, index=df.index)


def bollinger_reversion(df, n=20, k=2.0):
    """Buy a close under the lower band, exit at the average."""
    c = df["close"]
    m, s = c.rolling(n).mean(), c.rolling(n).std(ddof=0)
    lower = m - k * s
    pos, cur = [], 0.0
    for ci, lo, mi in zip(c.values, lower.values, m.values):
        if np.isnan(lo):
            pos.append(0.0)
            continue
        if cur == 0.0 and ci < lo:
            cur = 1.0
        elif cur == 1.0 and ci >= mi:
            cur = 0.0
        pos.append(cur)
    return pd.Series(pos, index=df.index)


def vol_target_trend(df, n=100, target=0.40, vol_n=20, max_lev=1.0):
    """Trend filter, sized so the position targets an annual volatility."""
    c = df["close"]
    trend = (c > c.rolling(n).mean()).astype(float)
    rv = c.pct_change().rolling(vol_n).std(ddof=0) * np.sqrt(infer_ppy(df.index))
    size = (target / rv).clip(upper=max_lev).fillna(0.0)
    return trend * size


def trend_with_stop(df, n=100, atr_n=14, atr_mult=3.0):
    """Trend filter plus a trailing ATR stop; re-enters when price recovers."""
    c, h, l = df["close"], df["high"], df["low"]
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(atr_n).mean()
    ma = c.rolling(n).mean()
    pos, cur, peak = [], 0.0, 0.0
    for ci, a, m in zip(c.values, atr.values, ma.values):
        if np.isnan(a) or np.isnan(m):
            pos.append(0.0)
            continue
        if cur == 0.0 and ci > m:
            cur, peak = 1.0, ci
        elif cur == 1.0:
            peak = max(peak, ci)
            if ci < peak - atr_mult * a or ci < m:
                cur = 0.0
        pos.append(cur)
    return pd.Series(pos, index=df.index)


STRATEGIES = {
    "sma_trend": sma_trend,
    "dual_ma": dual_ma,
    "donchian": donchian,
    "ts_momentum": ts_momentum,
    "rsi_reversion": rsi_reversion,
    "bollinger_reversion": bollinger_reversion,
    "vol_target_trend": vol_target_trend,
    "trend_with_stop": trend_with_stop,
}
