from __future__ import annotations
from collections import defaultdict

def vintage_table(loans: list[dict], performance: list[dict], max_mob: int = 12) -> list[dict]:
    """Cumulative charged-off rate per origination vintage by months on book."""
    vintage_of = {l["loan_id"]: l["origination_month"] for l in loans}
    totals: dict[str,int] = defaultdict(int)
    for l in loans: totals[l["origination_month"]] += 1
    # earliest mob at which each loan charged off
    default_mob: dict[str,int] = {}
    for row in performance:
        if row["bucket"] == "charged_off":
            lid = row["loan_id"]
            if lid not in default_mob or row["month_on_book"] < default_mob[lid]:
                default_mob[lid] = row["month_on_book"]
    out = []
    for vintage in sorted(totals):
        for mob in range(1, max_mob+1):
            defaults = sum(1 for lid, dm in default_mob.items() if vintage_of.get(lid)==vintage and dm <= mob)
            out.append({"vintage": vintage, "month_on_book": mob, "loans": totals[vintage],
                        "cumulative_defaults": defaults,
                        "cumulative_default_rate": round(defaults/totals[vintage],6) if totals[vintage] else 0.0})
    return out
