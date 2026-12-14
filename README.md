<img src="assets/banner.png" alt="Derivatives Toolkit" width="100%">

Small Python library with the corporate-hedging calculations I worked through in Excel for a postgraduate course on derivatives: pricing currency forwards with the bank's margin, hedging a foreign-currency loan, extending a forward, futures margin accounts, interest-rate swaps, and choosing between a put option and a forward.

> **What this shows:** Corporate hedging in code: currency forwards with the bank's margin, loan hedges and options. Written so that a finance team can read the logic and check the numbers.

![Put vs forward](docs/put_vs_forward.png)

All numbers in this repository are **fictional**.

## What it does

| Module | Function | What it answers |
|---|---|---|
| `fx.py` | `forward_equilibrium` | No-arbitrage forward from spot and the two interest rates: `spot * (1 + r_quote*m/12) / (1 + r_base*m/12)` |
| `fx.py` | `counter_price` | Over-the-counter price: equilibrium minus the margin if the client sells the base currency forward, plus the margin if the client buys it |
| `fx.py` | `hedged_foreign_loan` | Borrow in a foreign currency and fix the repayment with a forward: what does it cost in EUR, and is it cheaper than a direct EUR loan? |
| `fx.py` | `roll_forward` | Extend a forward: cancel the old one at today's price, open a longer one, and get the effective rate to compare with the bank's proposal |
| `futures.py` | `margin_account` | Daily settlement of a futures position (long or short), with margin calls back to the initial margin when the balance drops below the maintenance level |
| `swaps.py` | `floating_to_fixed`, `fixed_to_floating_spread` | Convert a floating-rate loan to fixed (buy an IRS at the ask) or a fixed one to floating (sell at the bid) |
| `options.py` | `compare`, `breakeven_spot` | Put option (after premium) against a forward, and the spot above which the put wins |

Conventions: a quote such as EUR/USD 1.0850 means 1 EUR = 1.0850 USD; interest is simple (months / 12 of the annual rate).

## Run it

```bash
pip install -r requirements.txt
python src/run.py --chart docs/put_vs_forward.png
pytest
```

Excerpt of the demo output:

```
1) FX forward with the bank margin (EUR/USD 1.0850, USD 4.50%, EUR 3.00%, 6 months, margin 0.0020)
   equilibrium 1.09302 | client sells EUR 1.09102 | client buys EUR 1.09502
...
6) Put vs forward (strike = forward = 1.10, premium 0.04)
   the put only beats the forward if spot at maturity is above 1.14
```

With the forward at 1.10 and a premium of 0.04, the put is only worth it if the spot ends above 1.14: below that the forward gives a better result, and above it you walk away from the option and lose only the premium.

## How it was checked

The FX forward, the hedged-loan comparison, the forward extension and the margin account follow the spreadsheet where I solved the course exercises; running the same inputs through both gives the same results to 9 decimals or more. The swap and option functions are covered by hand-calculated tests. The tests in `tests/` use fictional numbers and also check identities (a forward with equal rates equals spot, long and short margin accounts mirror each other, rolling a forward at an unchanged rate keeps the rate).

## Limits

- Simple interest only, no day-count conventions and no holidays.
- Futures margin: the margin-call rule (top up to the initial margin when the balance falls below the maintenance level) is the usual exchange mechanism, not something specific to the course.
- No option pricing model (Black-Scholes, binomial) and no swap curve building; the swap equilibrium rate is an input.
- A teaching-level tool, not investment advice.
