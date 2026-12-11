from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class AnalyticsConfig:
    delinquency_buckets: list[str] = field(default_factory=lambda: ["current","30","60","90","120+","charged_off","paid_off"])
    default_bucket: str = "charged_off"
    min_loan_count: int = 10
    max_quarantine_rate: float = 0.2
    max_missing_rate: float = 0.05
    segments: list[str] = field(default_factory=lambda: ["grade","purpose"])
    vintage_max_mob: int = 12

    @classmethod
    def from_file(cls, path: str | Path) -> "AnalyticsConfig":
        data = json.loads(Path(path).read_text())
        gates = data.get("dq_gates", {})
        return cls(
            delinquency_buckets=data.get("delinquency_buckets", cls().delinquency_buckets),
            default_bucket=data.get("default_bucket", "charged_off"),
            min_loan_count=gates.get("min_loan_count", 10),
            max_quarantine_rate=gates.get("max_quarantine_rate", 0.2),
            max_missing_rate=gates.get("max_missing_rate", 0.05),
            segments=data.get("segments", ["grade","purpose"]),
            vintage_max_mob=data.get("vintage_max_mob", 12),
        )

def default_config_path() -> Path:
    return Path(__file__).resolve().parents[2] / "config" / "analytics.json"

def load_config(path: str | Path | None = None) -> AnalyticsConfig:
    p = Path(path) if path else default_config_path()
    return AnalyticsConfig.from_file(p) if p.exists() else AnalyticsConfig()
