from __future__ import annotations
from dataclasses import dataclass

REQUIRED_LOAN = ("loan_id","origination_month","term_months","principal","grade","purpose","monthly_payment")
VALID_GRADES = {"A","B","C","D","E"}
VALID_BUCKETS = {"current","30","60","90","120+","charged_off","paid_off"}

@dataclass
class QuarantineRecord:
    record_id: str
    reason: str
    record: dict

def validate_loans(loans: list[dict]) -> tuple[list[dict], list[QuarantineRecord]]:
    valid, quarantined, seen = [], [], set()
    for loan in loans:
        lid = str(loan.get("loan_id","<missing>"))
        missing = [f for f in REQUIRED_LOAN if loan.get(f) in (None,"")]
        if missing:
            quarantined.append(QuarantineRecord(lid, f"missing_fields:{','.join(missing)}", loan)); continue
        if lid in seen:
            quarantined.append(QuarantineRecord(lid, "duplicate_loan_id", loan)); continue
        seen.add(lid)
        if loan["grade"] not in VALID_GRADES:
            quarantined.append(QuarantineRecord(lid, f"invalid_grade:{loan['grade']}", loan)); continue
        if not isinstance(loan["principal"], (int,float)) or loan["principal"] <= 0:
            quarantined.append(QuarantineRecord(lid, "non_positive_principal", loan)); continue
        if not isinstance(loan["term_months"], int) or loan["term_months"] <= 0:
            quarantined.append(QuarantineRecord(lid, "invalid_term_months", loan)); continue
        valid.append(loan)
    return valid, quarantined

def validate_performance(rows: list[dict], valid_loan_ids: set[str]) -> tuple[list[dict], list[QuarantineRecord]]:
    valid, quarantined = [], []
    for row in rows:
        rid = str(row.get("loan_id","<missing>"))
        if row.get("loan_id") not in valid_loan_ids:
            quarantined.append(QuarantineRecord(rid, "unknown_loan_id", row)); continue
        if row.get("bucket") not in VALID_BUCKETS:
            quarantined.append(QuarantineRecord(rid, f"invalid_bucket:{row.get('bucket')}", row)); continue
        if not isinstance(row.get("month_on_book"), int) or row["month_on_book"] < 1:
            quarantined.append(QuarantineRecord(rid, "invalid_month_on_book", row)); continue
        if not isinstance(row.get("balance"), (int,float)) or row["balance"] < 0:
            quarantined.append(QuarantineRecord(rid, "negative_balance", row)); continue
        valid.append(row)
    return valid, quarantined
