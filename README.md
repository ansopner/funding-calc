# funding-calc

A tiny command-line calculator for perpetual futures funding: how much does it
cost (or pay) to hold a position for a given time?

No dependencies, just Python 3.9+.

## Usage

```bash
python funding.py --notional 10000 --rate 0.01 --hours 72 --side long --leverage 10
```

Example output:

```
Side:               LONG
Funding periods:    9.00
Funding:            you PAY $9.00
As % of notional:   +0.0900%
As % of margin:     +0.90% (margin $1,000.00)
Annualized (APR):   +10.95% (positive = cost to you)
```

| Option | Meaning | Default |
|---|---|---|
| `--notional` | Position size in USD | required |
| `--rate` | Funding rate in percent per interval (e.g. `0.01`) | required |
| `--hours` | How long you hold the position, in hours | required |
| `--interval` | Funding interval in hours | 8 |
| `--side` | `long` or `short` | long |
| `--leverage` | Shows funding as a percentage of margin | optional |

## How it works

- Positive rate: longs pay shorts. Negative rate: shorts pay longs.
- Periods = `hours / interval`
- Funding = `notional * rate% * periods` (sign depends on your side)
- APR = `rate% * (8760 / interval)`, simple and not compounded

Real exchanges use the mark price at each funding time and may change the rate
between intervals, so treat the result as an estimate and check the actual
funding history on your exchange.

## Tests

```bash
pip install pytest
pytest
```

## Disclaimer

Educational tool, not financial advice.
