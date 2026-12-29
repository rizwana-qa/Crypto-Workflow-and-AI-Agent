# Crypto data workflow + AI agent

**Question:** Which coin was the most volatile over the last 30 days, and is each coin above or below its 30-day average?

This project is for education only and is not financial advice.

## What this repo has

- `crypto_workflow.py`: the data workflow. It gets daily candles from the Kraken public API, calculates metrics, applies two rules, and writes a report to `reports/`. It does not call any AI model.
- `agent.py`: an AI agent built on top of the workflow. It uses the workflow functions as tools and answers questions in plain English.

## What the data showed

Based on the committed daily reports, data dates 2026-10-31 to 2026-12-27 (56 dates):

| Pair | Daily volatility, range | High (above 3.5%) | More than 5% below average | Within 5% | More than 5% above |
|---|---|---|---|---|---|
| XBTUSD | 1.49% to 4.67% | 23 | 49 | 7 | 0 |
| ETHUSD | 1.89% to 4.18% | 22 | 45 | 11 | 0 |
| SOLUSD | 2.17% to 4.71% | 23 | 51 | 5 | 0 |

- The most volatile coin changed over time: ETH led on 25 dates, SOL on 17 and BTC on 14.
- No coin was more than 5% above its 30-day average on any of these dates.
- Each reading covers a 30-day window, so neighbouring dates share most of their data. These are not 56 independent observations.

## How to run

1. Install Python 3 and open this folder in VS Code.
2. Install the package: `pip install -r requirements.txt`
3. Run the workflow: `python3 crypto_workflow.py` (Windows: `python crypto_workflow.py`). A report appears in `reports/`.
4. To use the agent, get a free Groq key and set it for this terminal only:
   - Mac: `export GROQ_API_KEY="your key"`
   - Windows PowerShell: `$env:GROQ_API_KEY="your key"`
5. Ask a question: `python3 agent.py "Which coin was most volatile, and is Bitcoin above its average?"`

Never put your key in a file or push it to GitHub.

## How it works

The workflow fetches 720 daily candles per coin and drops the last one, because it is not finished. It takes the last 30 finished days and calculates the average close, the % distance from that average, daily volatility (standard deviation of daily % returns), and maximum drawdown. Two rules turn the numbers into labels. Then it writes a Markdown report.

The agent adds an AI model on top. The model never calculates anything. It chooses a tool (`get_metrics` or `read_latest_report`), our code runs it, and the model explains the result.

## Rules and thresholds

- **High volatility:** daily volatility above 3.5%.
- **Well above or below average:** more than 5% away from the 30-day average.

Both are fixed cut-offs chosen to keep the labels simple. They are not statistically fitted or backtested. In the period above, the 3.5% rule marked about 40% of readings as high for each coin, so it did separate calmer windows from rougher ones. The 5% band marked most readings as well below average, which reflects this period and may not hold in others.

## Agent guardrails

- Only the coins in `PAIRS` can be requested.
- Maximum of 6 steps per question.
- The prompt forbids buy and sell language, and the code also checks every answer and replaces advice with a refusal.
- Every tool call is printed so you can see what the agent did.

## Spot check

"Vs average" can be recalculated from any report as `(latest close / 30-day average - 1) * 100`. For the sample below:

| Pair | Calculation | Result | Report |
|---|---|---|---|
| XBTUSD | (49244.1 / 49146.88 - 1) * 100 | 0.20% | 0.2% |
| ETHUSD | (1577.92 / 1509.63 - 1) * 100 | 4.52% | 4.52% |
| SOLUSD | (59.75 / 60.99 - 1) * 100 | -2.03% | -2.04% |

The 0.01 point difference for SOL comes from using the rounded average shown in the report.

## Sample output

### Crypto volatility report

**Question:** Which coin was the most volatile over the last 30 days, and is each coin above or below its 30-day average?
**Data up to:** 2026-12-27 (last finished daily candle)
**Report created:** 2026-12-28 12:55 UTC

| Pair | Latest close | 30-day average | Vs average | Volatility (daily) | Max drawdown |
|---|---|---|---|---|---|
| XBTUSD | 49244.1 | 49146.88 | 0.2% | 4.67% | -28.23% |
| SOLUSD | 59.75 | 60.99 | -2.04% | 4.32% | -25.29% |
| ETHUSD | 1577.92 | 1509.63 | 4.52% | 4.04% | -20.16% |

#### What the numbers show

- XBTUSD had the highest volatility (4.67% daily).
- XBTUSD: volatility is high, and the price is close to its average.
- SOLUSD: volatility is high, and the price is close to its average.
- ETHUSD: volatility is high, and the price is close to its average.

Rules used: volatility is called high above 3.5% daily. A price is called well above or below its average when it is more than 5.0% away.

These are observations about past data. This project is for education only and is not financial advice.
