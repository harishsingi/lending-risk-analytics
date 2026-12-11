from __future__ import annotations
from dataclasses import dataclass

@dataclass
class GateResult:
    name: str
    passed: bool
    detail: str

def run_gates(loans: list[dict], performance: list[dict], quarantined_count: int, total_input: int,
              min_loan_count: int = 10, max_quarantine_rate: float = 0.2) -> list[GateResult]:
    results=[]
    results.append(GateResult("min_loan_count", len(loans) >= min_loan_count, f"{len(loans)} valid loans, minimum {min_loan_count}"))
    rate = quarantined_count/total_input if total_input else 0.0
    results.append(GateResult("quarantine_rate", rate <= max_quarantine_rate, f"quarantine rate {rate:.3f}, max {max_quarantine_rate}"))
    loan_ids={l["loan_id"] for l in loans}
    orphan=sum(1 for r in performance if r["loan_id"] not in loan_ids)
    results.append(GateResult("referential_integrity", orphan==0, f"{orphan} orphan performance rows"))
    # each loan should have contiguous months starting at 1
    from collections import defaultdict
    by_loan=defaultdict(list)
    for r in performance: by_loan[r["loan_id"]].append(r["month_on_book"])
    gaps=sum(1 for mobs in by_loan.values() if sorted(mobs)!=list(range(1, max(mobs)+1)))
    results.append(GateResult("contiguous_months", gaps==0, f"{gaps} loans with month gaps"))
    neg=sum(1 for r in performance if r["balance"]<0)
    results.append(GateResult("non_negative_balances", neg==0, f"{neg} negative balances"))
    return results

def gates_passed(gates: list[GateResult]) -> bool:
    return all(g.passed for g in gates)
