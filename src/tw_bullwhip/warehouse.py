"""DuckDB warehouse builder and SQL reconciliation for Project B."""
from __future__ import annotations

from pathlib import Path
import duckdb
import pandas as pd

SQL_FILES = [
    "01_schema.sql",
    "02_working_capital_ccc.sql",
    "03_tier_bullwhip_summary.sql",
    "04_reconciliation_and_divergence.sql",
]


def build_warehouse(
    db_path: str | Path,
    sql_dir: str | Path,
    universe_df: pd.DataFrame,
    panel_full_2018: pd.DataFrame,
    monthly_df: pd.DataFrame,
    moea_q_df: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Load 2018Q1+ raw IFRS base tables into DuckDB so SQL computes all LAG() windows independently."""
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    if db_file.exists():
        db_file.unlink()

    sql_path = Path(sql_dir)
    con = duckdb.connect(str(db_file))
    try:
        con.execute((sql_path / "01_schema.sql").read_text(encoding="utf-8"))

        q_raw_cols = [
            "stock_id",
            "quarter",
            "q_end",
            "revenue_ntd",
            "cogs_ntd",
            "gross_profit_ntd",
            "operating_income_ntd",
            "inventory_ntd",
            "receivables_ntd",
            "payables_ntd",
        ]
        m_cols = ["stock_id", "ym", "month_date", "quarter", "month_in_q", "revenue_ntd"]
        moea_cols = [
            "quarter", "eo_elec_usd_m", "eo_ict_usd_m", "eo_tech_usd_m",
            "prod_26", "prod_27", "inv_ratio_26", "inv_ratio_27", "inv_ratio_c",
        ]

        for tbl, df in [
            ("dim_companies", universe_df),
            ("fact_quarterly_ifrs", panel_full_2018[q_raw_cols]),
            ("fact_monthly_revenue", monthly_df[m_cols]),
            ("fact_moea_quarterly", moea_q_df[moea_cols]),
        ]:
            con.register("_tmp", df)
            con.execute(f"INSERT INTO {tbl} BY NAME SELECT * FROM _tmp")
            con.unregister("_tmp")

        for sfile in SQL_FILES[1:]:
            con.execute((sql_path / sfile).read_text(encoding="utf-8"))

        out = {
            "sql_working_capital": con.execute("SELECT * FROM vw_quarterly_working_capital ORDER BY stock_id, q_end").df(),
            "sql_tier_latest": con.execute("SELECT * FROM vw_tier_latest_ccc ORDER BY tier_rank").df(),
            "sql_rev_reconciliation": con.execute("SELECT * FROM vw_mops_vs_ifrs_reconciliation").df(),
            "sql_ai_divergence": con.execute("SELECT * FROM vw_ai_divergence_summary ORDER BY median_rev_growth_23_to_26_pct DESC").df(),
        }
    finally:
        con.close()
    return out
