from __future__ import annotations
from collections import defaultdict

def roll_rate_matrix(performance: list[dict]) -> dict[str, dict[str, float]]:
    """Month-to-month transition probabilities between delinquency buckets."""
    by_loan: dict[str, list[dict]] = defaultdict(list)
    for row in performance: by_loan[row["loan_id"]].append(row)
    counts: dict[str, dict[str,int]] = defaultdict(lambda: defaultdict(int))
    totals: dict[str,int] = defaultdict(int)
    for rows in by_loan.values():
        rows = sorted(rows, key=lambda r: r["month_on_book"])
        for a,b in zip(rows, rows[1:]):
            if b["month_on_book"] == a["month_on_book"]+1:
                counts[a["bucket"]][b["bucket"]] += 1; totals[a["bucket"]] += 1
    return {src: {dst: round(c/totals[src],6) for dst,c in sorted(dests.items())} for src,dests in sorted(counts.items()) if totals[src]}
