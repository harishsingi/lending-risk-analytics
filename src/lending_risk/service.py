from __future__ import annotations
from .config import AnalyticsConfig
from .validation import validate_loans, validate_performance
from .vintage import vintage_table
from .roll_rates import roll_rate_matrix
from .delinquency import delinquency_curve
from .segmentation import segment_summary
from .quality import run_gates, gates_passed

def analyse(loans: list[dict], performance: list[dict], config: AnalyticsConfig | None = None) -> dict:
    cfg = config or AnalyticsConfig()
    valid_loans, q_loans = validate_loans(loans)
    valid_perf, q_perf = validate_performance(performance, {l["loan_id"] for l in valid_loans})
    quarantined = q_loans + q_perf
    gates = run_gates(valid_loans, valid_perf, len(quarantined), len(loans)+len(performance),
                      min_loan_count=cfg.min_loan_count, max_quarantine_rate=cfg.max_quarantine_rate)
    segments={}
    for seg in cfg.segments:
        if valid_loans and seg in valid_loans[0]:
            segments[seg]=segment_summary(valid_loans, valid_perf, seg)
    return {
        "valid_loans": valid_loans, "valid_performance": valid_perf,
        "quarantined": quarantined,
        "vintage": vintage_table(valid_loans, valid_perf, max_mob=cfg.vintage_max_mob),
        "roll_rates": roll_rate_matrix(valid_perf),
        "delinquency": delinquency_curve(valid_perf),
        "segments": segments,
        "gates": gates, "gates_passed": gates_passed(gates),
    }
