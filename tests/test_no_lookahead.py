"""A signal on bar t may use only bars up to t.

Cut the data at several points: the signal computed on the short series must
equal the first part of the signal computed on the full series. If it does not,
the strategy peeks into the future and its backtest is fake."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from strategies import STRATEGIES


def make_bars(n=900, seed=7):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2022-01-03", periods=n, freq="D")
    c = 100 * np.exp(np.cumsum(rng.normal(0.0002, 0.02, n)))
    o = np.r_[c[0], c[:-1]] * (1 + rng.normal(0, 0.003, n))
    h = np.maximum(o, c) * (1 + rng.uniform(0, 0.01, n))
    l = np.minimum(o, c) * (1 - rng.uniform(0, 0.01, n))
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c}, index=idx)


def test_no_strategy_looks_ahead():
    df = make_bars()
    for name, fn in STRATEGIES.items():
        full = fn(df).fillna(0.0)
        for k in (400, 650, 800):
            part = fn(df.iloc[:k]).fillna(0.0)
            same = np.allclose(part.values, full.iloc[:k].values)
            assert same, f"{name} changes its past signal when future bars appear"


def test_every_strategy_returns_valid_positions():
    df = make_bars()
    for name, fn in STRATEGIES.items():
        p = fn(df)
        assert len(p) == len(df), name
        assert p.fillna(0.0).between(-1, 1).all(), name


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
