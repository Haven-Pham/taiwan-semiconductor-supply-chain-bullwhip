-- 02_working_capital_ccc.sql
-- Fully independent SQL calculation of DIO, DSO, DPO, CCC, Gross Margin & Implied Production
-- via LAG() window functions over 2018Q1+ base IFRS rows, filtered to 2019Q1+ analysis window.

CREATE OR REPLACE VIEW vw_quarterly_working_capital AS
WITH lagged AS (
    SELECT
        f.stock_id,
        f.quarter,
        f.q_end,
        f.revenue_ntd,
        f.cogs_ntd,
        f.gross_profit_ntd,
        f.inventory_ntd,
        f.receivables_ntd,
        f.payables_ntd,
        c.name_en,
        c.name_zh,
        c.tier,
        c.tier_rank,
        c.ai_exposure,
        LAG(f.inventory_ntd) OVER (PARTITION BY f.stock_id ORDER BY f.q_end) AS prev_inventory_ntd,
        LAG(f.receivables_ntd) OVER (PARTITION BY f.stock_id ORDER BY f.q_end) AS prev_receivables_ntd,
        LAG(f.payables_ntd) OVER (PARTITION BY f.stock_id ORDER BY f.q_end) AS prev_payables_ntd
    FROM fact_quarterly_ifrs f
    JOIN dim_companies c ON c.stock_id = f.stock_id
)
SELECT
    stock_id,
    name_en,
    name_zh,
    tier,
    tier_rank,
    ai_exposure,
    quarter,
    q_end,
    revenue_ntd,
    cogs_ntd,
    inventory_ntd,
    CASE WHEN cogs_ntd > 1e6 AND inventory_ntd IS NOT NULL AND prev_inventory_ntd IS NOT NULL
              AND (inventory_ntd + prev_inventory_ntd) >= 0
         THEN 0.5 * (inventory_ntd + prev_inventory_ntd) / cogs_ntd * 91.25
         ELSE NULL END AS dio_days,
    CASE WHEN revenue_ntd > 1e6 AND receivables_ntd IS NOT NULL AND prev_receivables_ntd IS NOT NULL
         THEN 0.5 * (receivables_ntd + prev_receivables_ntd) / revenue_ntd * 91.25
         ELSE NULL END AS dso_days,
    CASE WHEN cogs_ntd > 1e6 AND payables_ntd IS NOT NULL AND prev_payables_ntd IS NOT NULL
         THEN 0.5 * (payables_ntd + prev_payables_ntd) / cogs_ntd * 91.25
         ELSE NULL END AS dpo_days,
    CASE WHEN cogs_ntd > 1e6 AND revenue_ntd > 1e6
              AND inventory_ntd IS NOT NULL AND prev_inventory_ntd IS NOT NULL
              AND receivables_ntd IS NOT NULL AND prev_receivables_ntd IS NOT NULL
              AND payables_ntd IS NOT NULL AND prev_payables_ntd IS NOT NULL
         THEN (0.5 * (inventory_ntd + prev_inventory_ntd) / cogs_ntd
             + 0.5 * (receivables_ntd + prev_receivables_ntd) / revenue_ntd
             - 0.5 * (payables_ntd + prev_payables_ntd) / cogs_ntd) * 91.25
         ELSE NULL END AS ccc_days,
    CASE WHEN revenue_ntd > 1e6 THEN gross_profit_ntd / revenue_ntd * 100.0 ELSE NULL END AS gross_margin_pct,
    CASE WHEN cogs_ntd > 1e6 AND inventory_ntd IS NOT NULL AND prev_inventory_ntd IS NOT NULL
         THEN cogs_ntd + (inventory_ntd - prev_inventory_ntd)
         ELSE NULL END AS implied_production_ntd
FROM lagged
WHERE q_end >= DATE '2019-01-01';
