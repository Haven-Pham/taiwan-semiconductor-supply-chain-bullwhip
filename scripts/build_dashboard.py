"""Build dashboard/data.json for Project B with explicit string stock_id serialization."""
from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "reports" / "tables"
PROC = ROOT / "data" / "processed"
OUT_JSON = ROOT / "dashboard" / "data.json"


def _rec(df: pd.DataFrame) -> list[dict]:
    return json.loads(df.to_json(orient="records", date_format="iso"))


def build_dashboard_data() -> Path:
    kpis = json.loads((PROC / "summary_kpis.json").read_text(encoding="utf-8"))
    payload = {
        "kpis": kpis,
        "tiers": _rec(pd.read_csv(TABLES / "03_tier_bullwhip_ccc_summary.csv")),
        "firms": _rec(pd.read_csv(TABLES / "02_firm_bullwhip_ccc_scorecard.csv", dtype={"stock_id": str})),
        "tier_quarterly": _rec(pd.read_csv(TABLES / "04_tier_quarterly_trajectory.csv")),
        "regime_ccc": _rec(pd.read_csv(TABLES / "05_tier_ccc_by_regime.csv")),
        "lead_lag": _rec(pd.read_csv(TABLES / "06_moea_tier_lead_lag.csv")),
        "early_warning": _rec(pd.read_csv(TABLES / "07_monthly_rev_early_warning_oos.csv")),
        "signal_buckets": _rec(pd.read_csv(TABLES / "08_monthly_rev_signal_buckets.csv")),
        "ai_trajectory": _rec(pd.read_csv(TABLES / "09_ai_divergence_trajectory.csv")),
        "ai_firms": _rec(pd.read_csv(TABLES / "10_ai_divergence_firms.csv", dtype={"stock_id": str})),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Saved {OUT_JSON.relative_to(ROOT)} ({OUT_JSON.stat().st_size:,} bytes)")
    return OUT_JSON


if __name__ == "__main__":
    build_dashboard_data()
