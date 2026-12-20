# Sensex accumulation strategy optimization 1

An experiment on the EMA-band accumulation strategy: thirty-eight investment ladders, each
produced by a named arithmetic rule, each backtested on the S&P BSE Sensex and scored against
a benchmark that receives exactly the same total capital.

The question it answers: with the same budget spread differently across the seven EMA levels,
which distribution gives the highest XIRR over the Sensex, and what does each one cost in
drawdown, beta and volatility.

Companion to [sensex-accumulation-backtest](https://github.com/Deepakb13/sensex-accumulation-backtest),
which holds the single hard-coded ladder this experiment starts from. That repository is untouched.

## The strategy

Every trading day the close is compared with six exponential moving averages. The strategy
invests the amount that belongs to the deepest level the close sits below, and only that
amount: below all six it invests the deepest level's amount, not the sum. Above every EMA it
invests the base amount. On a day the index falls more than 2.5 percent, a Rs 500 lump is added
on top. The check can run every trading day or once a week on the last trading day.

| Level | Where the close sits |
| --- | --- |
| 0 | Above every EMA |
| 1 | Below EMA-10 |
| 2 | Below EMA-20 |
| 3 | Below EMA-30 |
| 4 | Below EMA-50 |
| 5 | Below EMA-100 |
| 6 | Below EMA-200 |

## The 38 ladders

Each rule fixes the shape of the seven amounts. Every rule's weights are then scaled so the
seven amounts sum to 450, the sum of the original hard-coded ladder, so all thirty-eight spend
the same budget and only the distribution differs. "Original hard-coded" is the starting
ladder, unchanged.

| Ladder | Family | Rule | Amounts (shallow to deep) |
| --- | --- | --- | --- |
| Original hard-coded | baseline | 10, 20, 30, 40, 50, 100, 200 | 10 · 20 · 30 · 40 · 50 · 100 · 200 |
| Flat | flat | w = 1 for every level | 64.3 · 64.3 · 64.3 · 64.3 · 64.3 · 64.3 · 64.3 |
| Linear, step 10 | linear | w = 10 x (k + 1) | 16.1 · 32.1 · 48.2 · 64.3 · 80.4 · 96.4 · 112.5 |
| Geometric, ratio 1.25 | geometric | w = 1.25^k | 29.9 · 37.3 · 46.6 · 58.3 · 72.9 · 91.1 · 113.9 |
| Geometric, ratio 1.4 | geometric | w = 1.4^k | 18.9 · 26.4 · 37 · 51.8 · 72.5 · 101.5 · 142 |
| Geometric, ratio 1.5 | geometric | w = 1.5^k | 14 · 21 · 31.5 · 47.2 · 70.8 · 106.2 · 159.3 |
| Geometric, ratio 1.75 | geometric | w = 1.75^k | 6.9 · 12 · 21 · 36.7 · 64.3 · 112.4 · 196.8 |
| Geometric, ratio 2 | geometric | w = 2^k | 3.5 · 7.1 · 14.2 · 28.3 · 56.7 · 113.4 · 226.8 |
| Geometric, ratio 2.25 | geometric | w = 2.25^k | 1.9 · 4.4 · 9.8 · 22 · 49.6 · 111.5 · 250.9 |
| Geometric, ratio 2.5 | geometric | w = 2.5^k | 1.1 · 2.8 · 6.9 · 17.3 · 43.3 · 108.2 · 270.4 |
| Geometric, ratio 3 | geometric | w = 3^k | 0.4 · 1.2 · 3.7 · 11.1 · 33.3 · 100 · 300.1 |
| Geometric, ratio 4 | geometric | w = 4^k | 0.1 · 0.3 · 1.3 · 5.3 · 21.1 · 84.4 · 337.5 |
| Power 0.5 (square root) | power | w = sqrt(k + 1) | 33.4 · 47.2 · 57.8 · 66.8 · 74.7 · 81.8 · 88.3 |
| Power 1.5 | power | w = (k + 1)^1.5 | 7.3 · 20.7 · 38.1 · 58.6 · 81.9 · 107.7 · 135.7 |
| Power 2 (squares) | power | w = (k + 1)^2 | 3.2 · 12.9 · 28.9 · 51.4 · 80.4 · 115.7 · 157.5 |
| Power 3 (cubes) | power | w = (k + 1)^3 | 0.6 · 4.6 · 15.5 · 36.7 · 71.7 · 124 · 196.9 |
| Power 4 | power | w = (k + 1)^4 | 0.1 · 1.5 · 7.8 · 24.6 · 60.1 · 124.7 · 231.1 |
| Logarithmic, natural | logarithmic | w = 1 + ln(k + 1) | 29 · 49.1 · 60.8 · 69.2 · 75.6 · 80.9 · 85.4 |
| Logarithmic, base 2 | logarithmic | w = 1 + log2(k + 1) | 23.3 · 46.6 · 60.3 · 70 · 77.5 · 83.6 · 88.8 |
| Logarithmic, base 10 | logarithmic | w = 1 + log10(k + 1) | 42 · 54.7 · 62.1 · 67.4 · 71.4 · 74.8 · 77.6 |
| Fibonacci numbers | number sequence | w = F(k + 1): 1, 1, 2, 3, 5, 8, 13 | 13.6 · 13.6 · 27.3 · 40.9 · 68.2 · 109.1 · 177.3 |
| Lucas numbers | number sequence | w = 1, 3, 4, 7, 11, 18, 29 | 6.2 · 18.5 · 24.7 · 43.2 · 67.8 · 111 · 178.8 |
| Prime numbers | number sequence | w = k-th prime: 2, 3, 5, 7, 11, 13, 17 | 15.5 · 23.3 · 38.8 · 54.3 · 85.3 · 100.9 · 131.9 |
| Twin primes | number sequence | w = 3, 5, 7, 11, 13, 17, 19 | 18 · 30 · 42 · 66 · 78 · 102 · 114 |
| Triangular numbers | number sequence | w = k(k + 1)/2: 1, 3, 6, 10, 15, 21, 28 | 5.4 · 16.1 · 32.1 · 53.6 · 80.4 · 112.5 · 150 |
| Golden ratio powers | golden ratio | w = phi^k, phi = (1 + sqrt 5) / 2 | 9.9 · 16.1 · 26 · 42 · 68 · 110 · 178 |
| Golden ratio, linear | golden ratio | w = 1 + (phi - 1) x k | 22.5 · 36.4 · 50.4 · 64.3 · 78.2 · 92.1 · 106 |
| Exponential, e^(k/2) | exponential | w = e^(k / 2) | 9.1 · 15 · 24.7 · 40.7 · 67.2 · 110.7 · 182.6 |
| Exponential, e^k | exponential | w = e^k | 0.7 · 1.9 · 5.2 · 14.2 · 38.5 · 104.7 · 284.7 |
| Linear, no base allocation | linear | w = 10 x k, so nothing above every EMA | 0 · 21.4 · 42.9 · 64.3 · 85.7 · 107.1 · 128.6 |
| Harmonic, 1/(7 - k) | harmonic | w = 1/(7 - k) | 24.8 · 28.9 · 34.7 · 43.4 · 57.9 · 86.8 · 173.6 |
| Factorial numbers | number sequence | w = k!: 1, 1, 2, 6, 24, 120, 720 | 0.5 · 0.5 · 1 · 3.1 · 12.4 · 61.8 · 370.7 |
| Mersenne numbers | number sequence | w = 2^k - 1: 0, 1, 3, 7, 15, 31, 63 | 0 · 3.8 · 11.2 · 26.2 · 56.2 · 116.2 · 236.2 |
| Catalan numbers | number sequence | w = 1, 1, 2, 5, 14, 42, 132 | 2.3 · 2.3 · 4.6 · 11.4 · 32 · 95.9 · 301.5 |
| Prime squares | number sequence | w = p^2 for the first seven primes | 2.7 · 6.1 · 16.9 · 33.1 · 81.8 · 114.2 · 195.3 |
| Sigmoid (logistic) | sigmoid | w = 1 / (1 + e^-(k - 3)) | 6.1 · 15.3 · 34.6 · 64.3 · 94 · 113.2 · 122.5 |
| Inverted linear, step 10 (control) | control | w = 10 x (7 - k) | 112.5 · 96.4 · 80.4 · 64.3 · 48.2 · 32.1 · 16.1 |
| Inverted geometric 1.5 (control) | control | w = 1.5^(6 - k) | 159.3 · 106.2 · 70.8 · 47.2 · 31.5 · 21 · 14 |

## The benchmark

Each ladder gets its own benchmark, sized to that ladder: the strategy's total capital over the
window divided by the number of weekly intervals, invested every Friday at the close. Both
sides then put in exactly the same money, so the comparison is of return per rupee. The
benchmark's XIRR comes out the same for every ladder because it is the same evenly spaced
series scaled by a different constant, and XIRR does not change when every amount is scaled.

## The measures

- **XIRR**: the constant annual rate r with sum(amount / (1+r)^t) = final_value / (1+r)^T,
  t in years (act/365) from the first investment.
- **Alpha**: the strategy's XIRR minus its own benchmark's, in percentage points.
- **Value per rupee, R = value / capital in**: the account's value for every rupee put in.
  Every risk measure is computed on this series, because both sides are always fully invested
  in the same index and a time-weighted return would simply reproduce the index.
- **Drawdown**: the deepest fall in R from a previous peak. Average drawdown is the mean of
  the negative readings; days underwater is the share of days below a previous peak.
- **Standard deviation**: the daily change in R, annualised by the square root of 252.
- **Beta**: the strategy's daily change in R against the benchmark's.
- **Sharpe** = (XIRR - risk-free) / standard deviation.
- **Sortino** = (XIRR - risk-free) / downside deviation below zero.
- **Calmar** = XIRR / absolute maximum drawdown.

## The risk-reward frontier

The scatter plots each ladder's XIRR against its maximum drawdown, then fits a slope line through
as many strategies as the buffer allows:

1. Every pair of strategies proposes a line.
2. The line with the most strategies inside the buffer wins; ties go to the smallest total distance.
3. The winner is refitted by least squares on the strategies inside it, and that refit is kept only
   if it holds at least as many.

The buffer is adjustable and set as a share of the XIRR range, printed in percentage points in the
caption (default 2 percent, which is about 0.02 pp on the 20-year window). Above the band is the
good side: more XIRR than that drawdown would predict, so the strategy earns its risk. Below the
band is the reverse. Hovering a dot shows the strategy's name, XIRR, alpha, drawdown and rank.

On the 20-year Sensex window the fit runs at about +0.24 pp of XIRR per pp of extra drawdown and
puts 7 strategies above the band, with the original hard-coded ladder among them.

## Rolling windows

A single window ending today can flatter a rule that only suits one stretch of market. The rolling
table starts a window on the first trading day of every month (from the month the 200-day average is
warmed up), runs it for exactly the chosen length, and scores every strategy against its own benchmark
inside that window. A win is a window in which the strategy's XIRR beat the benchmark's.

Sample, built by `python3 api/build_rolling.py` into `api/data/rolling.json`:

- 5 years: 255 windows, 2000-10-18 to 2021-12-01
- 10 years: 195 windows, 2000-10-18 to 2016-12-01
- 15 years: 135 windows, 2000-10-18 to 2011-12-01
- 20 years: 75 windows, 2000-10-18 to 2006-12-01

Sensex, daily checks, Rs 500 lump on, by mean rank across all four lengths (win rate by length):

| Ladder | 5y / 10y / 15y / 20y win rate | Mean rank |
| --- | --- | --- |
| factorial | 92% / 100% / 100% / 100% | 1.8 |
| geo-4 | 92% / 100% / 100% / 100% | 2.7 |
| geo-3 | 92% / 100% / 100% / 100% | 3.7 |
| catalan | 92% / 100% / 100% / 100% | 4.7 |
| exp-one | 92% / 100% / 100% / 100% | 5.6 |
| ... | | |
| flat | 87% / 82% / 73% / 51% | 35.3 |
| inv-linear-10 | 44% / 16% / 10% / 0% | 36.3 |
| inv-geo-1.5 | 13% / 1% / 3% / 0% | 37.2 |

The aggressive ladders hold their place in every window length; the flat ladder loses its footing as
the window lengthens; both inverted controls lose to their benchmarks in almost every window. The
original hard-coded ladder wins 92 to 100 percent of its windows and ranks about 14th on average,
so its single-window rank is not an artefact of the end date.

The benchmark also appears as its own reference row under the comparison table, and as a diamond on
the risk-reward scatter, labelled with the ladder whose capital it is matched to.

## Results: Sensex, 20 years, 11 Dec 2006 to 11 Dec 2026, daily checks, risk-free 6.5 percent

| # | Ladder | XIRR | Bench | Alpha pp | Max DD | Beta | SD | Sharpe | Sortino | Calmar |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Factorial numbers | 11.35% | 10.55% | +0.80 | -60.1% | 1.002 | 20.7% | 0.234 | 0.335 | 0.189 |
| 2 | Geometric, ratio 4 | 11.32% | 10.55% | +0.77 | -60.2% | 1.002 | 20.7% | 0.233 | 0.333 | 0.188 |
| 3 | Geometric, ratio 3 | 11.29% | 10.55% | +0.73 | -60.2% | 1.002 | 20.7% | 0.231 | 0.331 | 0.188 |
| 4 | Catalan numbers | 11.28% | 10.55% | +0.73 | -60.0% | 1.001 | 20.7% | 0.231 | 0.331 | 0.188 |
| 5 | Exponential, e^k | 11.27% | 10.55% | +0.72 | -60.1% | 1.002 | 20.7% | 0.231 | 0.330 | 0.187 |
| 6 | Geometric, ratio 2.5 | 11.26% | 10.55% | +0.70 | -60.1% | 1.001 | 20.7% | 0.230 | 0.329 | 0.187 |
| 7 | Geometric, ratio 2.25 | 11.23% | 10.55% | +0.68 | -60.0% | 1.001 | 20.7% | 0.229 | 0.327 | 0.187 |
| 8 | Mersenne numbers | 11.22% | 10.55% | +0.67 | -60.0% | 1.001 | 20.7% | 0.228 | 0.327 | 0.187 |
| 9 | Power 4 | 11.21% | 10.55% | +0.66 | -60.1% | 1.001 | 20.7% | 0.228 | 0.326 | 0.187 |
| 10 | Geometric, ratio 2 | 11.20% | 10.55% | +0.65 | -59.8% | 1.001 | 20.7% | 0.227 | 0.325 | 0.187 |
| 11 | Power 3 (cubes) | 11.17% | 10.55% | +0.62 | -59.9% | 1.001 | 20.7% | 0.226 | 0.323 | 0.186 |
| 12 | Prime squares | 11.16% | 10.55% | +0.61 | -59.8% | 1.001 | 20.7% | 0.226 | 0.323 | 0.187 |
| 13 | Geometric, ratio 1.75 | 11.15% | 10.55% | +0.60 | -59.5% | 1.000 | 20.7% | 0.225 | 0.322 | 0.187 |
| 14 | Original hard-coded | 11.15% | 10.55% | +0.60 | -59.3% | 1.000 | 20.6% | 0.225 | 0.322 | 0.188 |
| 15 | Lucas numbers | 11.13% | 10.55% | +0.58 | -59.5% | 1.000 | 20.7% | 0.224 | 0.321 | 0.187 |
| 16 | Exponential, e^(k/2) | 11.12% | 10.55% | +0.57 | -59.4% | 1.000 | 20.6% | 0.224 | 0.321 | 0.187 |
| 17 | Golden ratio powers | 11.11% | 10.55% | +0.56 | -59.3% | 1.000 | 20.6% | 0.224 | 0.320 | 0.187 |
| 18 | Power 2 (squares) | 11.11% | 10.55% | +0.55 | -59.6% | 1.001 | 20.7% | 0.223 | 0.319 | 0.186 |
| 19 | Fibonacci numbers | 11.10% | 10.55% | +0.55 | -59.2% | 0.999 | 20.6% | 0.223 | 0.319 | 0.187 |
| 20 | Triangular numbers | 11.09% | 10.55% | +0.53 | -59.4% | 1.000 | 20.7% | 0.222 | 0.318 | 0.187 |
| 21 | Geometric, ratio 1.5 | 11.07% | 10.55% | +0.52 | -59.1% | 0.999 | 20.6% | 0.222 | 0.317 | 0.187 |
| 22 | Linear, no base allocation | 11.07% | 10.55% | +0.52 | -59.4% | 1.001 | 20.7% | 0.221 | 0.317 | 0.186 |
| 23 | Harmonic, 1/(7 - k) | 11.06% | 10.55% | +0.51 | -58.7% | 0.998 | 20.6% | 0.221 | 0.317 | 0.189 |
| 24 | Power 1.5 | 11.06% | 10.55% | +0.50 | -59.2% | 1.000 | 20.6% | 0.221 | 0.316 | 0.187 |
| 25 | Sigmoid (logistic) | 11.03% | 10.55% | +0.48 | -59.3% | 1.000 | 20.6% | 0.220 | 0.314 | 0.186 |
| 26 | Geometric, ratio 1.4 | 11.03% | 10.55% | +0.47 | -58.9% | 0.999 | 20.6% | 0.219 | 0.315 | 0.187 |
| 27 | Prime numbers | 11.02% | 10.55% | +0.47 | -59.0% | 0.999 | 20.6% | 0.219 | 0.314 | 0.187 |
| 28 | Linear, step 10 | 10.98% | 10.55% | +0.43 | -58.8% | 0.999 | 20.6% | 0.217 | 0.311 | 0.187 |
| 29 | Twin primes | 10.97% | 10.55% | +0.42 | -58.8% | 0.999 | 20.6% | 0.217 | 0.311 | 0.186 |
| 30 | Golden ratio, linear | 10.94% | 10.55% | +0.39 | -58.6% | 0.998 | 20.6% | 0.216 | 0.309 | 0.187 |
| 31 | Geometric, ratio 1.25 | 10.94% | 10.55% | +0.38 | -58.5% | 0.998 | 20.6% | 0.215 | 0.309 | 0.187 |
| 32 | Logarithmic, base 2 | 10.90% | 10.55% | +0.35 | -58.5% | 0.998 | 20.6% | 0.214 | 0.306 | 0.186 |
| 33 | Logarithmic, natural | 10.88% | 10.55% | +0.32 | -58.4% | 0.998 | 20.6% | 0.212 | 0.305 | 0.186 |
| 34 | Power 0.5 (square root) | 10.87% | 10.55% | +0.31 | -58.3% | 0.997 | 20.6% | 0.212 | 0.304 | 0.186 |
| 35 | Logarithmic, base 10 | 10.81% | 10.55% | +0.26 | -58.2% | 0.997 | 20.6% | 0.210 | 0.301 | 0.186 |
| 36 | Flat | 10.72% | 10.55% | +0.16 | -58.0% | 0.995 | 20.5% | 0.205 | 0.295 | 0.185 |
| 37 | Inverted linear, step 10 (control) | 10.47% | 10.55% | -0.08 | -57.9% | 0.993 | 20.5% | 0.194 | 0.278 | 0.181 |
| 38 | Inverted geometric 1.5 (control) | 10.41% | 10.55% | -0.15 | -58.0% | 0.992 | 20.5% | 0.191 | 0.274 | 0.179 |

The original hard-coded ladder ranks 14 of 38 with 11.15% XIRR against a
10.55% benchmark, alpha +0.60 pp.

## Data

Daily closes for the S&P BSE Sensex (api/data/sensex.csv, Yahoo ^BSESN) and Nifty 50
(api/data/nifty50.csv), 3 Jan 2000 to 11 Dec 2026: 6,642 and 6,643 trading days. Both start in
2000 so the 200-day EMA is warmed up before the earliest 20-year window, which begins in
December 2006. The same files as the companion repository.

## Run it

    python3 api/index.py            # http://localhost:8000
    python3 api/backtest.py sensex 20

No third-party packages: the engine is the Python standard library.

## API

    GET /api/run?index=sensex&years=20&variant=daily&rf=6.5&lump=1&ladder=original

Returns every ladder's metrics; add ladder=<id> to also get that ladder's value-per-rupee
series for the chart.

## Layout

    api/ladders.py      the 38 rules and their scaled amounts
    api/backtest.py     engine: EMAs, levels, cash flows, XIRR, drawdown, beta, ratios
    api/index.py        HTTP handler: the page and /api/run
    api/index.html      the page (no build step, no CDN)
    api/data/*.csv      daily closes
    api/data/rolling.json  precomputed rolling-window win rates
    api/build_rolling.py   rebuilds that file (takes about five minutes)
    vercel.json         routing and bundle config

## Caveats

- Index price only. No dividends, brokerage, STT, stamp duty, expense ratio or capital gains
  tax. The strategy trades far more often than the benchmark, so real costs would hit it
  harder than shown.
- The amounts are fixed nominal rupees held constant for two decades. Scaling them with the
  index level or with income would change the results.
- Signals use the same day's close and invest at that close. A one-day lag moves the numbers
  by less than 0.05 pp.
- Risk measures are on value per rupee, not on a time-weighted net asset value. Beta close to
  1 is the honest reading for a strategy that is always fully invested in the same index; what
  the ladder changes is when the money goes in.
