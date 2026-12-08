-- 01_schema.sql
-- Relational schema for 100% real TWSE/TPEx/MOPS financial & MOEA macro data in DuckDB.
-- fact_quarterly_ifrs stores raw IFRS base quarters starting 2018Q1 so SQL LAG() windows
-- compute DIO, DSO, DPO, CCC, and implied production independently for 2019Q1 onward.

CREATE OR REPLACE TABLE dim_companies (
    stock_id VARCHAR PRIMARY KEY,
    name_en VARCHAR NOT NULL,
    name_zh VARCHAR NOT NULL,
    tier VARCHAR NOT NULL,
    market VARCHAR NOT NULL,
    ai_exposure VARCHAR NOT NULL,
    tier_rank INTEGER NOT NULL
);

CREATE OR REPLACE TABLE fact_quarterly_ifrs (
    stock_id VARCHAR NOT NULL,
    quarter VARCHAR NOT NULL,
    q_end DATE NOT NULL,
    revenue_ntd DOUBLE,
    cogs_ntd DOUBLE,
    gross_profit_ntd DOUBLE,
    operating_income_ntd DOUBLE,
    inventory_ntd DOUBLE,
    receivables_ntd DOUBLE,
    payables_ntd DOUBLE
);

CREATE OR REPLACE TABLE fact_monthly_revenue (
    stock_id VARCHAR NOT NULL,
    ym VARCHAR NOT NULL,
    month_date DATE NOT NULL,
    quarter VARCHAR NOT NULL,
    month_in_q INTEGER NOT NULL,
    revenue_ntd DOUBLE NOT NULL
);

CREATE OR REPLACE TABLE fact_moea_quarterly (
    quarter VARCHAR PRIMARY KEY,
    eo_elec_usd_m DOUBLE,
    eo_ict_usd_m DOUBLE,
    eo_tech_usd_m DOUBLE,
    prod_26 DOUBLE,
    prod_27 DOUBLE,
    inv_ratio_26 DOUBLE,
    inv_ratio_27 DOUBLE,
    inv_ratio_c DOUBLE
);
