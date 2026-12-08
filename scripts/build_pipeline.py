"""Build DuckDB warehouse, compute all real-data analytical tables, and export summary_kpis.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tw_bullwhip.analytics import (
    compute_ai_divergence,
    compute_bullwhip_by_tier,
    compute_ccc_by_regime,
    compute_moea_tier_lead_lag,
    compute_tier_significance,
    evaluate_monthly_revenue_early_warning,
)
from tw_bullwhip.metrics import (
    build_quarterly_panel,
    load_moea_quarterly,
    reconcile_with_twse_openapi,
)
from tw_bullwhip.universe import get_universe_df
from tw_bullwhip.warehouse import build_warehouse


def main() -> int:
    raw_dir = ROOT / "data" / "raw"
    proc_dir = ROOT / "data" / "processed"
    tables_dir = ROOT / "reports" / "tables"
    sql_dir = ROOT / "sql"
    proc_dir.mkdir(parents=True, exist_ok=True)
    tables_dir.mkdir(parents=True, exist_ok=True)

    print("1/6 Loading MOEA macro and 35-company real MOPS/IFRS panel...")
    universe = get_universe_df()
    moea_m, moea_q = load_moea_quarterly(raw_dir)
    panel, panel_full_2018, monthly = build_quarterly_panel(raw_dir)
    twse_recon = reconcile_with_twse_openapi(raw_dir, monthly)

    panel.to_csv(proc_dir / "quarterly_panel.csv", index=False)
    monthly.to_csv(proc_dir / "monthly_revenue_panel.csv", index=False)
    universe.to_csv(proc_dir / "company_universe.csv", index=False)

    print("2/6 Building DuckDB warehouse and running independent SQL views...")
    sql_out = build_warehouse(proc_dir / "tw_bullwhip.duckdb", sql_dir, universe, panel_full_2018, monthly, moea_q)

    print("3/6 Computing 5-Tier Bullwhip & Working Capital (DIO/DSO/DPO/CCC)...")
    firm_summary, tier_summary = compute_bullwhip_by_tier(panel, panel_full_2018)
    tier_quarterly, regime_ccc = compute_ccc_by_regime(panel, firm_summary)
    tier_tests = compute_tier_significance(firm_summary)

    print("4/6 Computing MOEA Export-Order Lead-Lag across Tiers...")
    lead_lag = compute_moea_tier_lead_lag(tier_quarterly, moea_q, max_lag=4)

    print("5/6 Running Strictly Out-of-Sample Monthly Revenue Early-Warning Models...")
    ew_summary, ew_buckets = evaluate_monthly_revenue_early_warning(panel, firm_summary)

    print("6/6 Running AI-Levered vs. Broad/Mature Divergence Analysis...")
    ai_traj, ai_firms, ai_stats = compute_ai_divergence(panel, firm_summary)

    exports = {
        "01_moea_quarterly.csv": moea_q,
        "02_firm_bullwhip_ccc_scorecard.csv": firm_summary,
        "03_tier_bullwhip_ccc_summary.csv": tier_summary,
        "04_tier_quarterly_trajectory.csv": tier_quarterly,
        "05_tier_ccc_by_regime.csv": regime_ccc,
        "06_moea_tier_lead_lag.csv": lead_lag,
        "07_monthly_rev_early_warning_oos.csv": ew_summary,
        "08_monthly_rev_signal_buckets.csv": ew_buckets,
        "09_ai_divergence_trajectory.csv": ai_traj,
        "10_ai_divergence_firms.csv": ai_firms,
        "11_twse_openapi_reconciliation.csv": twse_recon,
        "12_sql_mops_vs_ifrs_reconciliation.csv": sql_out["sql_rev_reconciliation"],
        "13_tier_significance_tests.csv": tier_tests,
    }
    for fn, df in exports.items():
        df.to_csv(tables_dir / fn, index=False)

    sql_rec = sql_out["sql_rev_reconciliation"].iloc[0].to_dict()
    twse_matched = twse_recon.dropna(subset=["diff_pct"])
    latest_q = str(panel["quarter"].max())
    latest_m = str(monthly["ym"].max())

    # Top bullwhip & CCC facts
    phys_firms = firm_summary[firm_summary["has_physical_inventory"] == 1]
    nowcast_dio = ew_summary[ew_summary["task"] == "PreFiling_Nowcast_DIO_Jump_10d"].iloc[0].to_dict()
    nowcast_gm = ew_summary[ew_summary["task"] == "PreFiling_Nowcast_GM_Drop_2pp"].iloc[0].to_dict()
    next_dio = ew_summary[ew_summary["task"] == "NextQuarter_Forecast_DIO_Jump_10d"].iloc[0].to_dict()
    tt = tier_tests.set_index("metric")

    def _tier_test(metric: str) -> dict:
        r = tt.loc[metric]
        return {
            "tier_medians_t1_to_t5": r["tier_medians_t1_to_t5"],
            "monotonic": bool(r["monotonic_across_tiers"]),
            "kruskal_wallis_p": float(r["kruskal_wallis_p"]),
            "spearman_rho_vs_tier_rank": float(r["spearman_rho_vs_tier_rank"]),
            "spearman_p": float(r["spearman_p"]),
            "t1_vs_t5_mannwhitney_p": float(r["t1_vs_t5_mannwhitney_p"]),
        }

    summary_kpis = {
        "universe": {
            "total_companies": int(len(universe)),
            "physical_inventory_companies": int(len(phys_firms)),
            "excluded_pure_ip_companies": firm_summary.loc[firm_summary["has_physical_inventory"] == 0, "stock_id"].tolist(),
            "twse_companies": int((universe["market"] == "TWSE").sum()),
            "tpex_companies": int((universe["market"] == "TPEx").sum()),
            "quarters_range": f"{panel['quarter'].min()} to {latest_q}",
            "latest_quarter": latest_q,
            "latest_monthly_rev_ym": latest_m,
            "company_quarter_obs": int(len(panel)),
            "monthly_rev_obs": int(len(monthly)),
        },
        "reconciliation": {
            "mops_vs_ifrs_matched_quarters": int(sql_rec["matched_company_quarters"]),
            "mops_vs_ifrs_median_abs_diff_pct": float(sql_rec["median_abs_diff_pct"]),
            "mops_vs_ifrs_within_1pct_share": float(sql_rec["share_within_1pct"]),
            "twse_openapi_checked_firms": int(len(twse_matched)),
            "twse_openapi_latest_ym": str(twse_matched["ym"].iloc[0]) if not twse_matched.empty else "",
            "twse_openapi_max_abs_diff_pct": round(float(twse_matched["diff_pct"].abs().max()), 4) if not twse_matched.empty else None,
        },
        "bullwhip": {
            "firms_with_bullwhip_gt_1": int((phys_firms["bullwhip_ratio"] > 1.0).sum()),
            "share_firms_bw_gt_1_pct": round(float((phys_firms["bullwhip_ratio"] > 1.0).mean() * 100.0), 1),
            "overall_median_bullwhip": round(float(phys_firms["bullwhip_ratio"].median()), 3),
            "highest_bw_tier": str(tier_summary.loc[tier_summary["median_bullwhip_ratio"].idxmax(), "tier"]),
            "highest_bw_tier_median": float(tier_summary["median_bullwhip_ratio"].max()),
            "lowest_bw_tier": str(tier_summary.loc[tier_summary["median_bullwhip_ratio"].idxmin(), "tier"]),
            "lowest_bw_tier_median": float(tier_summary["median_bullwhip_ratio"].min()),
        },
        "tier_significance": {
            "bullwhip_ratio": _tier_test("bullwhip_ratio"),
            "dio_swing_days": _tier_test("dio_swing_days"),
            "latest_dio_days": _tier_test("latest_dio_days"),
            "latest_ccc_days": _tier_test("latest_ccc_days"),
        },
        "working_capital_latest": {
            "tier_summary": tier_summary[
                ["tier", "median_bullwhip_ratio", "latest_median_dio_days", "latest_median_dso_days", "latest_median_dpo_days", "latest_median_ccc_days", "latest_median_gm_pct"]
            ].to_dict(orient="records"),
            "highest_ccc_tier": str(tier_summary.loc[tier_summary["latest_median_ccc_days"].idxmax(), "tier"]),
            "highest_ccc_days": float(tier_summary["latest_median_ccc_days"].max()),
            "lowest_ccc_tier": str(tier_summary.loc[tier_summary["latest_median_ccc_days"].idxmin(), "tier"]),
            "lowest_ccc_days": float(tier_summary["latest_median_ccc_days"].min()),
        },
        "early_warning_oos": {
            "prefiling_dio_auc": float(nowcast_dio["test_roc_auc"]),
            "prefiling_dio_auc_ci95": [float(nowcast_dio["test_auc_ci95_low"]), float(nowcast_dio["test_auc_ci95_high"])],
            "prefiling_dio_lift": float(nowcast_dio["model_precision_lift"]),
            "prefiling_dio_lift_ci95_low": float(nowcast_dio["model_lift_ci95_low"]),
            "prefiling_dio_precision_pct": float(nowcast_dio["model_alert_precision_pct"]),
            "prefiling_dio_alert_hits": f"{int(nowcast_dio['model_alert_hits_n'])}/{int(nowcast_dio['model_alerts_n'])}",
            "prefiling_dio_base_rate_pct": float(nowcast_dio["test_base_rate_pct"]),
            "prefiling_dio_rule_precision_pct": float(nowcast_dio["simple_rule_precision_pct"]),
            "prefiling_dio_rule_lift": float(nowcast_dio["simple_rule_lift"]),
            "prefiling_gm_auc": float(nowcast_gm["test_roc_auc"]),
            "prefiling_gm_auc_ci95": [float(nowcast_gm["test_auc_ci95_low"]), float(nowcast_gm["test_auc_ci95_high"])],
            "prefiling_gm_lift": float(nowcast_gm["model_precision_lift"]),
            "next_q_dio_auc": float(next_dio["test_roc_auc"]),
            "next_q_dio_auc_ci95": [float(next_dio["test_auc_ci95_low"]), float(next_dio["test_auc_ci95_high"])],
            "next_q_dio_lift": float(next_dio["model_precision_lift"]),
            "next_q_dio_rule_precision_pct": float(next_dio["simple_rule_precision_pct"]),
            "next_q_dio_rule_lift": float(next_dio["simple_rule_lift"]),
            "next_q_dio_rule_lift_ci95_low": float(next_dio["simple_rule_lift_ci95_low"]),
            "next_q_dio_rule_hits": f"{int(next_dio['simple_rule_hits_n'])}/{int(next_dio['simple_rule_alerts_n'])}",
            "tasks_with_auc_ci_excluding_05": int((ew_summary["test_auc_ci95_low"] > 0.5).sum()),
        },
        "ai_divergence": ai_stats,
    }
    (proc_dir / "summary_kpis.json").write_text(json.dumps(summary_kpis, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("\n=== TIER BULLWHIP & WORKING CAPITAL SUMMARY ===")
    print(tier_summary[["tier", "physical_inv_firms", "median_bullwhip_ratio", "tier_aggregate_bullwhip", "median_dio_swing_days", "latest_median_dio_days", "latest_median_ccc_days", "latest_median_gm_pct"]].to_string(index=False))
    print("\n=== TIER SIGNIFICANCE TESTS ===")
    print(tier_tests[["metric", "tier_medians_t1_to_t5", "kruskal_wallis_p", "spearman_rho_vs_tier_rank", "spearman_p", "t1_vs_t5_mannwhitney_p"]].to_string(index=False))
    print("\n=== MONTHLY REVENUE EARLY WARNING (OUT-OF-SAMPLE 2024-2026) ===")
    print(ew_summary[["task", "test_n", "test_base_rate_pct", "test_roc_auc", "test_auc_ci95_low", "test_auc_ci95_high", "model_alert_precision_pct", "model_precision_lift", "model_lift_ci95_low", "simple_rule_precision_pct", "simple_rule_lift"]].to_string(index=False))
    print("\n=== AI DIVERGENCE & RECONCILIATION ===")
    print(json.dumps({"reconciliation": summary_kpis["reconciliation"], "ai_divergence": ai_stats}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
