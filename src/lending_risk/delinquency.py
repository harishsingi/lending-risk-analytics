from __future__ import annotations
from collections import defaultdict

def delinquency_curve(performance: list[dict]) -> list[dict]:
    """Share of active loans 30+, 60+, 90+ days past due by months on book."""
    by_mob: dict[int, list[dict]] = defaultdict(list)
    for row in performance: by_mob[row["month_on_book"]].append(row)
    out=[]
    for mob in sorted(by_mob):
        rows=by_mob[mob]; n=len(rows)
        def share(buckets): return round(sum(1 for r in rows if r["bucket"] in buckets)/n,6) if n else 0.0
        out.append({"month_on_book": mob, "loans": n,
                    "rate_30_plus": share({"30","60","90","120+","charged_off"}),
                    "rate_60_plus": share({"60","90","120+","charged_off"}),
                    "rate_90_plus": share({"90","120+","charged_off"}),
                    "charged_off_rate": share({"charged_off"})})
    return out
