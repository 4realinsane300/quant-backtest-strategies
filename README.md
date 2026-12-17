![Quant Backtest Strategies: 28 strategies on real BTC data, buy and hold vs the rest](assets/cover.png)

# quant-backtest-strategies

A quant research playbook for AI agents, plus the small engine to check it.
14 skills, 28 classic strategies, one backtest engine that charges costs and
shows every result next to buy-and-hold.

**Works on any asset with daily bars: stocks, ETFs, FX, futures, crypto.**
Bring your own csv. The engine does not care what the asset is.


---

## What is this?

Most "AI trading" demos show a number that only goes up. This repo does the
opposite: it makes your AI test an idea on real bars, with fees and slippage,
and then try to break its own result.

- `skills/` 14 short `SKILL.md` files an agent reads before it works
  (data hygiene, trend, momentum, mean reversion, volatility targeting,
  sizing, risk limits, costs, walk-forward, overfitting, allocation,
  execution, reporting, paper loop)
- `strategies/` 28 rule-based strategies (trend, breakout, momentum, mean reversion, filters, calendar) with round textbook defaults, none tuned on your data
- `backtest/` vectorised engine: signal at the close, trade on the next bar,
  fees and slippage on every position change
- `run_all.py` every strategy on your csv, next to buy-and-hold
- `sweep.py` every strategy at many settings: how often does it really work
- `compare.py` the same strategies on many assets, one table
- `robustness.py` parameter sweep and time-split check
- `AGENTS.md` the rules an agent must follow
- `examples/prompt.md` a prompt that turns ChatGPT, Claude or Codex into a
  backtest terminal on top of this repo

## Quick start

```bash
pip install -r requirements.txt
python tests/test_engine.py
python run_all.py data/bars.csv
python robustness.py data/bars.csv
python sweep.py data/bars.csv
python compare.py data/spy.csv data/eurusd.csv data/btc.csv
```

`bars.csv` is your own daily data: `timestamp,open,high,low,close`, or a
Yahoo / Stooq style export with `Date,Open,High,Low,Close[,Adj Close][,Volume]`
(see `data/README.md`).

## Any asset, not only crypto

| | stocks / ETFs | FX | futures | crypto |
|---|---|---|---|---|
| bars per year | 252 (auto) | ~260 (`--ppy 260`) | 252 (auto) | 365 (auto) |
| prices to use | adjusted for splits & dividends (`Adj Close` is applied) | spot or continuous | continuous / back-adjusted | spot |
| set `--fee` / `--slip` to | your broker's cost + the bid-ask spread | spread | commission + slippage | exchange fee + slippage |

Things to know before you trust a number on another market:
- The defaults (10 bps fee + 5 bps slippage per side) are placeholders. Replace them with what your market really costs.
- Positions are long or flat. No borrow cost, no financing, no short selling, no margin.
- Daily bars only. Overnight gaps are inside the bar, you cannot exit inside them.
- Stocks: use split and dividend adjusted data, and watch for survivorship bias (a list of today's winners is not a fair test).
- One asset proves little. Run `compare.py` on several and look at how many strategies make money on all of them, not at the best chart.
- Your data licence decides whether you may share results. This repo ships no data.

## Use it with an AI

1. Open ChatGPT, Claude or Codex.
2. Paste the prompt from `examples/prompt.md`.
3. Give it this repo and your csv.
4. It reads `AGENTS.md`, runs the tests and the backtests, and reports back.

## Example run (one crypto file)

One daily BTC file, 2024-11-28 to 2026-11-18 (721 bars), fee 10 bps and
slippage 5 bps per side, every strategy at its default setting.
Holding lost money in this window, so "beats holding" is an easy bar.

| strategy | total return | max drawdown | trades |
|---|---|---|---|
| trend_low_vol | +10.5% | -15.4% | 22 |
| rsi2_dip | +8.7% | -4.4% | 20 |
| vol_target_trend | +7.1% | -25.8% | 78 |
| sma_trend | +7.0% | -25.7% | 20 |
| vol_expansion | -0.6% | -20.2% | 24 |
| keltner_breakout | -0.8% | -26.4% | 16 |
| trend_with_stop | -4.4% | -28.3% | 30 |
| rsi_trend | -6.3% | -35.4% | 30 |
| aroon | -6.8% | -33.2% | 34 |
| ema_cross | -7.6% | -32.4% | 30 |
| ibs_reversion | -10.6% | -20.3% | 156 |
| turn_of_month | -13.1% | -31.9% | 48 |
| rsi_reversion | -13.7% | -24.5% | 9 |
| triple_ma | -13.9% | -26.8% | 10 |
| adx_trend | -15.3% | -31.4% | 22 |
| macd | -16.0% | -34.6% | 60 |
| bollinger_reversion | -17.4% | -39.1% | 27 |
| supertrend | -18.9% | -40.0% | 20 |
| ts_momentum | -20.4% | -38.7% | 8 |
| high_proximity | -20.8% | -26.7% | 30 |
| donchian | -21.7% | -32.3% | 14 |
| cci_reversion | -22.4% | -45.6% | 43 |
| dual_ma | -23.7% | -40.6% | 8 |
| stochastic_reversion | -26.1% | -47.7% | 49 |
| momentum_skip | -28.5% | -39.9% | 9 |
| ma_slope | -28.9% | -41.3% | 5 |
| bollinger_breakout | -32.2% | -37.3% | 30 |
| buy_and_hold | -32.5% | -53.1% | 1 |
| sell_in_may | -41.1% | -48.2% | 5 |

`sweep.py` on the same file runs every strategy at many round-number
settings: **373 backtests across 28 strategies. 87 made money (23%).
338 beat holding (91%). Median -13.1%, worst -52.5%, best +29.4%.**
Beating a falling asset is not the same as winning. That is the point.

![373 backtests: 87 made money, 286 lost money](assets/sweep_distribution.png)

`robustness.py` on the same file: the plain trend rule made money at 3 of 6
settings, momentum at 0 of 5, breakout at 0 of 7, and the sign of most
results flipped between the first 60% and the last 40% of the data.

Read the table with care. This is one asset in one 2-year window, and with
28 strategies a few will look good by luck alone (the more you try, the better
the best one looks). Run `compare.py` on other assets before you trust a rule.

## Rules

See `AGENTS.md`. Short version: paper only, no invented data, always compare
with holding, report the worst setting and the median, never promise a result.

## License

MIT. Check your data licence before you share results.
