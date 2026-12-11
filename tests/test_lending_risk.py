from lending_risk.config import AnalyticsConfig
from lending_risk.synthetic import generate_portfolio
from lending_risk.service import analyse
from lending_risk.validation import validate_loans, validate_performance
from lending_risk.vintage import vintage_table
from lending_risk.roll_rates import roll_rate_matrix
from lending_risk.delinquency import delinquency_curve

def _portfolio():
    return generate_portfolio(n_loans=60, seed=7, months=12)

def test_synthetic_is_deterministic():
    a,_ = generate_portfolio(n_loans=10, seed=3)
    b,_ = generate_portfolio(n_loans=10, seed=3)
    assert a == b

def test_validate_quarantines_missing_and_duplicate():
    loans=[{"loan_id":"L1","origination_month":"2025-01","term_months":36,"principal":1000,"grade":"A","purpose":"medical","monthly_payment":30},
           {"loan_id":"L1","origination_month":"2025-01","term_months":36,"principal":1000,"grade":"A","purpose":"medical","monthly_payment":30},
           {"loan_id":"L2","origination_month":"2025-01","term_months":36,"principal":1000,"grade":"Z","purpose":"medical","monthly_payment":30}]
    valid,q = validate_loans(loans)
    assert len(valid)==1 and len(q)==2
    assert {x.reason for x in q} >= {"duplicate_loan_id"}

def test_validate_performance_unknown_loan():
    valid,q = validate_performance([{"loan_id":"NOPE","month_on_book":1,"bucket":"current","balance":100}], {"L1"})
    assert valid==[] and q[0].reason=="unknown_loan_id"

def test_vintage_rates_monotonic():
    loans,perf=_portfolio()
    table=vintage_table(loans,perf,max_mob=12)
    by_v={}
    for r in table: by_v.setdefault(r["vintage"],[]).append(r["cumulative_default_rate"])
    for rates in by_v.values():
        assert rates==sorted(rates)

def test_roll_rates_sum_to_one():
    _,perf=_portfolio()
    matrix=roll_rate_matrix(perf)
    assert matrix
    for src,dests in matrix.items():
        assert abs(sum(dests.values())-1.0) < 1e-5

def test_delinquency_ordering():
    _,perf=_portfolio()
    for row in delinquency_curve(perf):
        assert row["rate_30_plus"] >= row["rate_60_plus"] >= row["rate_90_plus"] >= row["charged_off_rate"]

def test_higher_grades_default_more():
    loans,perf=_portfolio()
    result=analyse(loans,perf,AnalyticsConfig(min_loan_count=10))
    grades={r["value"]:r["default_rate"] for r in result["segments"]["grade"]}
    # E should not be safer than A on this synthetic rule over a decent sample
    assert grades.get("E",0) >= grades.get("A",0)

def test_analyse_gates_pass_on_clean_data():
    loans,perf=_portfolio()
    result=analyse(loans,perf,AnalyticsConfig(min_loan_count=10))
    assert result["gates_passed"] is True

def test_analyse_quarantines_bad_loan():
    loans,perf=_portfolio()
    bad=[{"loan_id":"BAD","origination_month":"2025-01","term_months":36,"principal":-1,"grade":"B","purpose":"medical","monthly_payment":10}]
    result=analyse(loans+bad,perf,AnalyticsConfig(min_loan_count=10))
    assert any(q.record_id=="BAD" for q in result["quarantined"])

def test_segments_cover_all_loans():
    loans,perf=_portfolio()
    result=analyse(loans,perf,AnalyticsConfig(min_loan_count=10))
    total=sum(r["loans"] for r in result["segments"]["grade"])
    assert total==len(result["valid_loans"])

def test_config_defaults():
    cfg=AnalyticsConfig()
    assert cfg.default_bucket=="charged_off" and "grade" in cfg.segments
