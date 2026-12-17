# Prompt for ChatGPT, Claude or Codex

Copy everything inside the box. Attach your `bars.csv` or put it in `data/`.
Any asset with daily bars works: stocks, ETFs, FX, futures, crypto.

```
Build a quant backtest terminal from the GitHub repository I give you in my next message.

Read AGENTS.md first and follow it. Then read every skills/*/SKILL.md.

1. Clone the repo, install requirements, run the tests.
2. Run run_all.py, robustness.py and sweep.py on my csv. If I give several assets, run compare.py too.
   Ask me what fee and slippage my market really has before you trust a number.
3. Build a local web page (localhost) that shows:
   - the equity curve of every strategy next to buy-and-hold
   - the metrics table with costs included
   - the robustness result: how many settings made money
   - a log of what each step did
4. Label everything "BACKTEST on past data".

Rules: paper only, no real orders, no exchange keys. Do not invent numbers.
If a step fails, say so and stop. Show where a strategy loses to holding.

When the page is ready, open it and tell me what you found, what failed,
and one decision for me.
```
