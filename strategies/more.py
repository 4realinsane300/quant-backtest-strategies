"""Twenty more classic rule-based strategies. Long or flat, decided at the
close of each bar and traded on the next one by the engine.

Round textbook defaults on purpose: nothing here is tuned on your data.
Every function uses only data up to and including the current bar
(tests/test_no_lookahead.py checks that for all of them)."""
from __future__ import annotations
import numpy as np
import pandas as pd


# ---------------------------------------------------------------- helpers
def _atr(df, n):
    c, h, l = df["close"], df["high"], df["low"]
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(n).mean()


def _rsi(c, n):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def _hold(index, enter, exit_):
    """Go long when `enter` is true, stay long until `exit_` is true."""
    cur, out = 0.0, []
    for e, x in zip(np.asarray(enter, dtype=bool), np.asarray(exit_, dtype=bool)):
        if cur == 0.0 and e:
            cur = 1.0
        elif cur == 1.0 and x:
            cur = 0.0
        out.append(cur)
    return pd.Series(out, index=index)


# ------------------------------------------------------------------ trend
def ema_cross(df, fast=12, slow=26):
    """Long while the fast EMA is above the slow EMA."""
    c = df["close"]
    return (c.ewm(span=fast, adjust=False).mean() > c.ewm(span=slow, adjust=False).mean()).astype(float)


def macd(df, fast=12, slow=26, signal=9):
    """Long while the MACD line is above its signal line."""
    c = df["close"]
    line = c.ewm(span=fast, adjust=False).mean() - c.ewm(span=slow, adjust=False).mean()
    return (line > line.ewm(span=signal, adjust=False).mean()).astype(float)


def triple_ma(df, a=10, b=50, c_=200):
    """Long only when 10 > 50 > 200 bar averages (all three agree)."""
    c = df["close"]
    ma, mb, mc = (c.rolling(x).mean() for x in (a, b, c_))
    return ((ma > mb) & (mb > mc)).astype(float)


def ma_slope(df, n=100, k=10):
    """Long while the n-bar average is rising versus k bars ago."""
    m = df["close"].rolling(n).mean()
    return (m > m.shift(k)).astype(float)


def supertrend(df, n=10, mult=3.0):
    """Classic SuperTrend: ATR bands that only tighten while the trend holds."""
    c, h, l = df["close"].values, df["high"].values, df["low"].values
    atr = _atr(df, n).values
    hl2 = (h + l) / 2
    bub, blb = hl2 + mult * atr, hl2 - mult * atr
    fub, flb = np.full(len(c), np.nan), np.full(len(c), np.nan)
    trend, pos = 0, []
    for i in range(len(c)):
        if np.isnan(atr[i]):
            pos.append(0.0)
            continue
        if np.isnan(fub[i - 1]) if i else True:
            fub[i], flb[i] = bub[i], blb[i]
            trend = 1 if c[i] > hl2[i] else 0
        else:
            fub[i] = bub[i] if (bub[i] < fub[i - 1] or c[i - 1] > fub[i - 1]) else fub[i - 1]
            flb[i] = blb[i] if (blb[i] > flb[i - 1] or c[i - 1] < flb[i - 1]) else flb[i - 1]
            if trend == 0 and c[i] > fub[i]:
                trend = 1
            elif trend == 1 and c[i] < flb[i]:
                trend = 0
        pos.append(float(trend))
    return pd.Series(pos, index=df.index)


def adx_trend(df, n=14, threshold=25):
    """Long when ADX says the trend is strong and +DI is above -DI."""
    h, l, c = df["high"], df["low"], df["close"]
    up, dn = h.diff(), -l.diff()
    plus = np.where((up > dn) & (up > 0), up, 0.0)
    minus = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    a = 1 / n
    atr = tr.ewm(alpha=a, adjust=False).mean()
    pdi = 100 * pd.Series(plus, index=df.index).ewm(alpha=a, adjust=False).mean() / atr
    mdi = 100 * pd.Series(minus, index=df.index).ewm(alpha=a, adjust=False).mean() / atr
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)
    adx = dx.ewm(alpha=a, adjust=False).mean()
    ok = (adx > threshold) & (pdi > mdi)
    ok.iloc[: 2 * n] = False
    return ok.astype(float)


def aroon(df, n=25, level=70):
    """Long when the n-bar high is recent (Aroon up high and above Aroon down)."""
    h, l = df["high"], df["low"]
    up = h.rolling(n + 1).apply(lambda x: 100 * np.argmax(x) / n, raw=True)
    dn = l.rolling(n + 1).apply(lambda x: 100 * np.argmin(x) / n, raw=True)
    return ((up > level) & (up > dn)).astype(float)


# --------------------------------------------------------------- breakout
def keltner_breakout(df, n=20, mult=2.0):
    """Enter above EMA + mult*ATR, exit back under the EMA."""
    c = df["close"]
    ema = c.ewm(span=n, adjust=False).mean()
    upper = ema + mult * _atr(df, n)
    return _hold(df.index, (c > upper).values, (c < ema).values)


def bollinger_breakout(df, n=20, k=2.0):
    """Enter above the upper Bollinger band, exit under the middle."""
    c = df["close"]
    m, s = c.rolling(n).mean(), c.rolling(n).std(ddof=0)
    return _hold(df.index, (c > m + k * s).values, (c < m).values)


def vol_expansion(df, n=14, mult=1.5, exit_n=10):
    """Enter after a bar that rose by more than mult*ATR, exit under an EMA."""
    c = df["close"]
    big = (c - c.shift()) > mult * _atr(df, n)
    return _hold(df.index, big.values, (c < c.ewm(span=exit_n, adjust=False).mean()).values)


# --------------------------------------------------------------- momentum
def momentum_skip(df, lookback=120, skip=20):
    """Return from lookback to skip bars ago is positive (skips the latest move)."""
    c = df["close"]
    return ((c.shift(skip) / c.shift(lookback) - 1) > 0).astype(float)


def high_proximity(df, n=100, pct=0.05):
    """Long while price sits within pct of its n-bar high."""
    c = df["close"]
    return (c >= c.rolling(n).max() * (1 - pct)).astype(float)


def rsi_trend(df, n=14, up=55, down=45):
    """Use RSI as a trend gauge: long above `up`, flat under `down`."""
    r = _rsi(df["close"], n)
    return _hold(df.index, (r > up).values, (r < down).values)


# -------------------------------------------------------- mean reversion
def rsi2_dip(df, n=2, buy_below=10, trend_n=200, exit_n=5):
    """Buy a very short-term dip inside a long uptrend, exit over the fast average."""
    c = df["close"]
    enter = (_rsi(c, n) < buy_below) & (c > c.rolling(trend_n).mean())
    return _hold(df.index, enter.values, (c > c.rolling(exit_n).mean()).values)


def stochastic_reversion(df, n=14, buy_below=20, exit_above=50):
    """Buy when the stochastic %K is oversold, exit at the middle."""
    lo, hi = df["low"].rolling(n).min(), df["high"].rolling(n).max()
    k = 100 * (df["close"] - lo) / (hi - lo).replace(0, np.nan)
    return _hold(df.index, (k < buy_below).values, (k > exit_above).values)


def cci_reversion(df, n=20, buy_below=-100, exit_above=0):
    """Buy when CCI drops under -100, exit when it crosses zero."""
    tp = (df["high"] + df["low"] + df["close"]) / 3
    ma = tp.rolling(n).mean()
    dev = tp.rolling(n).apply(lambda x: np.mean(np.abs(x - x.mean())), raw=True)
    cci = (tp - ma) / (0.015 * dev.replace(0, np.nan))
    return _hold(df.index, (cci < buy_below).values, (cci > exit_above).values)


def ibs_reversion(df, buy_below=0.2, exit_above=0.7):
    """Internal bar strength: buy a close near the bar's low, exit near its high."""
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    ibs = (df["close"] - df["low"]) / rng
    return _hold(df.index, (ibs < buy_below).values, (ibs > exit_above).values)


# ---------------------------------------------------- filters / calendar
def trend_low_vol(df, n=100, vol_n=20, window=250):
    """Trend filter that only holds when volatility is below its own recent median."""
    c = df["close"]
    rv = c.pct_change().rolling(vol_n).std(ddof=0)
    calm = rv <= rv.rolling(window, min_periods=60).median()
    return ((c > c.rolling(n).mean()) & calm).astype(float)


def turn_of_month(df):
    """Calendar rule: long from the 28th through the 3rd of each month."""
    d = df.index.day
    return pd.Series(((d >= 28) | (d <= 3)).astype(float), index=df.index)


def sell_in_may(df):
    """Calendar rule: long from November through April only."""
    m = df.index.month
    return pd.Series(np.isin(m, (11, 12, 1, 2, 3, 4)).astype(float), index=df.index)


MORE = {
    "ema_cross": ema_cross, "macd": macd, "triple_ma": triple_ma, "ma_slope": ma_slope,
    "supertrend": supertrend, "adx_trend": adx_trend, "aroon": aroon,
    "keltner_breakout": keltner_breakout, "bollinger_breakout": bollinger_breakout,
    "vol_expansion": vol_expansion,
    "momentum_skip": momentum_skip, "high_proximity": high_proximity, "rsi_trend": rsi_trend,
    "rsi2_dip": rsi2_dip, "stochastic_reversion": stochastic_reversion,
    "cci_reversion": cci_reversion,
    "ibs_reversion": ibs_reversion,
    "trend_low_vol": trend_low_vol, "turn_of_month": turn_of_month, "sell_in_may": sell_in_may,
}
