# Lending Risk Analytics

Booked loan portfolio analytics built as governed data marts, not a
notebook: vintage analysis, roll rates, delinquency curves and segment
summaries, all behind data-quality gates with quarantine.

This is deliberately not an application scorer. Scoring decides on a
new application; this project analyses a portfolio that already
exists, which is where vintage, roll-rate and delinquency questions
live. Built from hands-on work with financial-services analytics:
fraud and eligibility modelling, forecasting, and governed reporting
pipelines. This recreation uses synthetic loans only.

## Pipeline at a glance

```
loans + monthly performance -> validation -> quarantine on failure
valid data -> vintage table (cumulative defaults by months on book)
           -> roll-rate matrix (bucket-to-bucket transitions)
           -> delinquency curve (30+ / 60+ / 90+ by months on book)
           -> segment summaries (grade, purpose)
all marts  -> data-quality gates (count, quarantine rate, integrity)
```

## What it does

- **Vintage analysis** - cumulative charged-off rate per origination
  month by months on book; each loan counts once, at its earliest
  charge-off, so curves are monotonic by construction.
- **Roll rates** - month-to-month transition probabilities between
  delinquency buckets, using only consecutive months on the same loan.
- **Delinquency curves** - 30+, 60+ and 90+ shares on one denominator
  per months-on-book, so the three rates are directly comparable.
- **Segmentation** - default and delinquency rates by grade and by
  purpose, using each loan's latest observed state exactly once.
- **Data-quality gates** - minimum loan count, quarantine-rate cap,
  referential integrity, contiguous months, non-negative balances.
  A failed gate is reported, never hidden.
- **Quarantine, never silently drop** - missing fields, duplicate
  ids, invalid grades or buckets, unknown loans and negative
  balances are quarantined with reasons.

## Quick start

```bash
pip install -e .
python -m lending_risk
pytest -q
```

The demo generates a synthetic portfolio, prints the delinquency
curve, the roll rates out of `current`, segment defaults by grade,
the gate results, and quarantines one malformed loan.

## Layout

```
config/analytics.json         buckets, gate thresholds, segments
examples/loans.json           two synthetic loans
src/lending_risk/
  validation.py               loan and performance checks, quarantine
  synthetic.py                deterministic synthetic portfolio
  vintage.py                  cumulative defaults by vintage x MOB
  roll_rates.py               bucket transition matrix
  delinquency.py              30+ / 60+ / 90+ curves
  segmentation.py             grade and purpose summaries
  quality.py                  data-quality gates
  service.py                  validate, build marts, run gates
  cli.py                      demo
tests/                        pytest suite (11 tests)
docs/design.md                why portfolio analytics, gate rationale
```

## Design choices

- **A booked book is not a scorecard.** Vintage and roll-rate tables
  answer ageing and movement questions a scorer cannot; keeping them
  separate keeps both honest.
- **Monotonic by construction.** Vintage defaults use the earliest
  charge-off month per loan, so a data glitch cannot make a cumulative
  curve go backwards.
- **Gates before marts are trusted.** The gate results ship with the
  analysis, so a consumer sees the evidence, not just the numbers.

Synthetic data only. No real datasets, credentials, or proprietary code.
