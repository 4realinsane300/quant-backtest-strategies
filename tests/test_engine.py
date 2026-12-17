import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from backtest import run, metrics, buy_and_hold, infer_ppy, load_csv

def bars(prices):
    idx = pd.date_range("2024-01-01", periods=len(prices), freq="D")
    p = pd.Series(prices, index=idx, dtype=float)
    return pd.DataFrame({"open": p, "high": p, "low": p, "close": p})

def test_signal_is_traded_next_bar():
    df = bars([100, 110, 121, 121])            # +10%, +10%, 0%
    pos = pd.Series([0, 1, 1, 1], index=df.index)  # decided at close of bar 1
    res = run(df, pos, fee_bps=0, slip_bps=0)
    # bar 1 return (+10%) must NOT be earned, bar 2 (+10%) is
    assert abs(res["equity"].iloc[1] - 1.0) < 1e-12
    assert abs(res["equity"].iloc[2] - 1.10) < 1e-12

def test_costs_are_charged_on_every_position_change():
    df = bars([100, 100, 100, 100, 100])
    pos = pd.Series([1, 0, 1, 0, 0], index=df.index)
    res = run(df, pos, fee_bps=10, slip_bps=0)
    assert res["turnover"].sum() == 4           # in, out, in, out
    assert res["equity"].iloc[-1] < 1.0

def test_buy_and_hold_matches_price_less_entry_cost():
    df = bars([100, 120, 150])
    res = buy_and_hold(df, fee_bps=0, slip_bps=0)
    assert abs(res["equity"].iloc[-1] - 1.5) < 1e-12

def test_metrics_keys():
    m = metrics(buy_and_hold(bars([100, 101, 99, 102])))
    for k in ("total_return", "cagr", "sharpe", "max_drawdown", "trades"):
        assert k in m

def test_bars_per_year_detected():
    weekdays = pd.bdate_range("2024-01-01", periods=60)
    alldays = pd.date_range("2024-01-01", periods=60, freq="D")
    assert infer_ppy(weekdays) == 252      # stocks, ETFs, futures
    assert infer_ppy(alldays) == 365       # crypto, 24/7

def test_loader_reads_yahoo_style_with_adjusted_close(tmp_path=None):
    import tempfile
    d = tempfile.mkdtemp()
    p = os.path.join(d, "stock.csv")
    open(p, "w").write("Date,Open,High,Low,Close,Adj Close,Volume\n"
                       "2024-01-02,100,102,99,100,50,1000\n"
                       "2024-01-03,101,103,100,102,51,1200\n")
    df = load_csv(p)
    assert abs(df["close"].iloc[0] - 50) < 1e-9     # scaled by Adj Close / Close
    assert abs(df["open"].iloc[0] - 50) < 1e-9
    assert len(df) == 2

def test_loader_reads_headerless_unix_seconds(tmp_path=None):
    import tempfile
    p = os.path.join(tempfile.mkdtemp(), "x.csv")
    open(p, "w").write("1732752000,10,11,9,10\n1732838400,10,12,9,11\n")
    df = load_csv(p)
    assert len(df) == 2 and df["close"].iloc[1] == 11

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
