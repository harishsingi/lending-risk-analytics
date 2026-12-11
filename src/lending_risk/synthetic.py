from __future__ import annotations
import random

GRADES = ["A","B","C","D","E"]
PURPOSES = ["debt_consolidation","home_improvement","major_purchase","small_business","medical"]
# Monthly deterioration probability by grade - higher grade letter, higher risk
_DETERIORATE = {"A":0.02,"B":0.04,"C":0.07,"D":0.11,"E":0.16}
_RECOVER = 0.35
_ORDER = ["current","30","60","90","120+","charged_off"]

def generate_portfolio(n_loans: int = 120, seed: int = 42, months: int = 12) -> tuple[list[dict], list[dict]]:
    rng = random.Random(seed)
    loans, performance = [], []
    vintages = ["2025-01","2025-02","2025-03","2025-04"]
    for i in range(n_loans):
        grade = rng.choices(GRADES, weights=[25,30,20,15,10])[0]
        principal = rng.choice([5000,8000,10000,12000,15000,20000])
        term = rng.choice([24,36,60])
        loan = {"loan_id": f"L{i+1:04d}", "origination_month": rng.choice(vintages),
                "term_months": term, "principal": principal, "grade": grade,
                "purpose": rng.choice(PURPOSES), "monthly_payment": round(principal/term*1.08,2)}
        loans.append(loan)
        state_idx = 0
        balance = float(principal)
        for mob in range(1, months+1):
            if state_idx < len(_ORDER)-1:
                r = rng.random()
                if state_idx == 0:
                    if r < _DETERIORATE[grade]:
                        state_idx = 1
                else:
                    # Deeper delinquency deteriorates faster and recovers slower
                    p_worse = min(0.55, _DETERIORATE[grade] * (1.5 + state_idx))
                    p_recover = max(0.08, _RECOVER - 0.07 * state_idx)
                    if r < p_worse:
                        state_idx += 1
                    elif r < p_worse + p_recover:
                        state_idx -= 1
            bucket = _ORDER[state_idx]
            balance = max(0.0, balance - loan["monthly_payment"]*0.85) if bucket != "charged_off" else balance
            if mob == months and balance <= loan["monthly_payment"]:
                bucket = "paid_off" if state_idx == 0 else bucket
            performance.append({"loan_id": loan["loan_id"], "month_on_book": mob, "bucket": bucket,
                                "balance": round(balance,2), "payment_made": bucket not in ("90","120+","charged_off")})
    return loans, performance
