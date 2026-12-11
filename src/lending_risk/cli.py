from __future__ import annotations
from .config import load_config
from .synthetic import generate_portfolio
from .service import analyse

def main() -> None:
    cfg = load_config()
    loans, performance = generate_portfolio()
    result = analyse(loans, performance, cfg)
    print(f"Loans: {len(result['valid_loans'])} valid, {len(result['quarantined'])} quarantined")
    print("\nDelinquency curve (by months on book):")
    for row in result["delinquency"]:
        print(f"  MOB {row['month_on_book']:>2}: 30+ {row['rate_30_plus']:.1%}  60+ {row['rate_60_plus']:.1%}  90+ {row['rate_90_plus']:.1%}  charged-off {row['charged_off_rate']:.1%}")
    print("\nRoll rates from 'current':")
    for dst, prob in result["roll_rates"].get("current", {}).items():
        print(f"  current -> {dst}: {prob:.1%}")
    print("\nSegments by grade:")
    for row in result["segments"].get("grade", []):
        print(f"  {row['value']}: n={row['loans']} default {row['default_rate']:.1%} delinquent {row['delinquency_rate']:.1%}")
    print("\nData-quality gates:")
    for g in result["gates"]:
        print(f"  [{'PASS' if g.passed else 'FAIL'}] {g.name}: {g.detail}")
    print(f"\nAll gates passed: {result['gates_passed']}")
    # demo quarantine
    bad = [{"loan_id":"BAD1","origination_month":"2025-01","term_months":36,"principal":-5,"grade":"B","purpose":"medical","monthly_payment":100}]
    demo = analyse(loans+bad, performance, cfg)
    print(f"Demo quarantine: {len(demo['quarantined'])} record(s) quarantined (bad principal loan)")

if __name__ == "__main__":
    main()
