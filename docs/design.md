# Design

## Why portfolio analytics, not another scorer

Scoring decides on a new application. This project analyses a book that
already exists: how each origination vintage performs as it ages, how
loans roll between delinquency states, and which segments carry the
losses. The questions, tables and failure modes are different.

## Governed marts

- Vintage table: one row per vintage x months-on-book, cumulative
  defaults over the vintage denominator. A loan counts once, at its
  earliest charge-off month, so the curve is monotonic by construction.
- Roll rates: transitions only between consecutive months on the same
  loan, so a gap in performance data cannot invent a transition.
- Delinquency curve: 30+/60+/90+ shares share one denominator per
  months-on-book, making the three rates directly comparable.
- Segments: latest observed state per loan, so a loan is counted once
  per segment table however long its history is.

## Data-quality gates

Marts are only trustworthy behind gates: minimum loan count, a cap on
the quarantine rate, referential integrity from performance to loans,
contiguous months per loan, and non-negative balances. A failed gate
is reported, not hidden, and the CLI surfaces it.

## Quarantine

Invalid loans and performance rows are quarantined with a reason
(missing fields, duplicate id, invalid grade or bucket, unknown loan,
negative balance). Nothing is silently dropped.
