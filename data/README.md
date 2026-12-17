# data

Put your own daily bars here, for example `data/bars.csv`. This folder is
git-ignored so you never publish data you do not have the rights to share.

Works for any asset with daily bars: stocks, ETFs, FX, futures, crypto.

Format 1, one row per bar, header optional:

    timestamp,open,high,low,close
    1732752000,95947,96652,94654,95638

Format 2, a header with names (Yahoo, Stooq and similar exports):

    Date,Open,High,Low,Close,Adj Close,Volume
    2024-01-02,187.15,188.44,183.89,185.64,184.29,82488700

`timestamp` is unix seconds or a date string. If `Adj Close` is present the
open, high, low and close are scaled by `Adj Close / Close`, so splits and
dividends are inside the returns.

Bars per year is detected: 365 if the file has weekend bars, otherwise 252.
Override with `--ppy`. This only changes annualised numbers (CAGR, volatility,
Sharpe), never the total return.

Write your own source and download date in your report.
