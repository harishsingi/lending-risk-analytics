from __future__ import annotations
from collections import defaultdict

def segment_summary(loans: list[dict], performance: list[dict], segment: str) -> list[dict]:
    seg_of = {l["loan_id"]: str(l[segment]) for l in loans}
    latest: dict[str, dict] = {}
    for row in performance:
        lid=row["loan_id"]
        if lid not in latest or row["month_on_book"] > latest[lid]["month_on_book"]:
            latest[lid]=row
    groups: dict[str, list[str]] = defaultdict(list)
    for l in loans: groups[str(l[segment])].append(l["loan_id"])
    out=[]
    for seg in sorted(groups):
        ids=groups[seg]; n=len(ids)
        defaults=sum(1 for lid in ids if latest.get(lid,{}).get("bucket")=="charged_off")
        delinq=sum(1 for lid in ids if latest.get(lid,{}).get("bucket") in ("30","60","90","120+"))
        principal=sum(l["principal"] for l in loans if str(l[segment])==seg)
        out.append({"segment": segment, "value": seg, "loans": n, "principal": principal,
                    "default_rate": round(defaults/n,6) if n else 0.0,
                    "delinquency_rate": round(delinq/n,6) if n else 0.0})
    return out
