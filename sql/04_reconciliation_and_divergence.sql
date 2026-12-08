-- 04_reconciliation_and_divergence.sql
-- Audit 1: MOPS 3-month sum vs. IFRS quarterly Revenue reconciliation.
-- Audit 2: AI-Levered vs. Broad/Mature divergence (2023 avg vs. 2026 YTD avg).

CREATE OR REPLACE VIEW vw_mops_vs_ifrs_reconciliation AS
WITH mops_q AS (
    SELECT
        stock_id,
        quarter,
        COUNT(*) AS months_in_q,
        SUM(revenue_ntd) AS mops_sum_rev_ntd
    FROM fact_monthly_revenue
    GROUP BY stock_id, quarter
    HAVING COUNT(*) = 3
),
joined AS (
    SELECT
        f.stock_id,
        f.quarter,
        f.revenue_ntd AS ifrs_rev_ntd,
        m.mops_sum_rev_ntd,
        ABS(f.revenue_ntd - m.mops_sum_rev_ntd) / NULLIF(f.revenue_ntd, 0) * 100.0 AS abs_diff_pct
    FROM fact_quarterly_ifrs f
    JOIN mops_q m ON m.stock_id = f.stock_id AND m.quarter = f.quarter
    WHERE f.revenue_ntd > 1e6
      AND f.q_end >= DATE '2019-01-01'
)
SELECT
    COUNT(*) AS matched_company_quarters,
    ROUND(MEDIAN(abs_diff_pct), 4) AS median_abs_diff_pct,
    ROUND(QUANTILE_CONT(abs_diff_pct, 0.90), 4) AS p90_abs_diff_pct,
    ROUND(AVG(CASE WHEN abs_diff_pct <= 1.0 THEN 100.0 ELSE 0.0 END), 2) AS share_within_1pct
FROM joined;

CREATE OR REPLACE VIEW vw_ai_divergence_summary AS
WITH phys_firms AS (
    SELECT stock_id
    FROM vw_quarterly_working_capital
    GROUP BY stock_id
    HAVING COUNT(dio_days) >= 16 AND MEDIAN(inventory_ntd) > 1e7
),
firm_comp AS (
    SELECT
        w.stock_id,
        w.ai_exposure,
        AVG(CASE WHEN w.quarter LIKE '2023%' THEN w.revenue_ntd END) AS rev_2023,
        AVG(CASE WHEN w.quarter LIKE '2026%' THEN w.revenue_ntd END) AS rev_2026,
        AVG(CASE WHEN w.quarter LIKE '2026%' THEN w.dio_days END) AS dio_2026,
        AVG(CASE WHEN w.quarter LIKE '2023%' THEN w.gross_margin_pct END) AS gm_2023,
        AVG(CASE WHEN w.quarter LIKE '2026%' THEN w.gross_margin_pct END) AS gm_2026
    FROM vw_quarterly_working_capital w
    JOIN phys_firms p ON p.stock_id = w.stock_id
    GROUP BY w.stock_id, w.ai_exposure
)
SELECT
    ai_exposure,
    COUNT(*) AS firms_n,
    ROUND(MEDIAN((rev_2026 / NULLIF(rev_2023, 0) - 1.0) * 100.0), 1) AS median_rev_growth_23_to_26_pct,
    ROUND(MEDIAN(dio_2026), 1) AS median_dio_2026,
    ROUND(MEDIAN(gm_2026 - gm_2023), 2) AS median_gm_delta_pp
FROM firm_comp
WHERE rev_2023 IS NOT NULL AND rev_2026 IS NOT NULL
GROUP BY ai_exposure;
-- Views carry no ORDER BY; callers sort.
