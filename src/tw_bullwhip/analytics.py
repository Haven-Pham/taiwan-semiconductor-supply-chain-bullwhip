"""Core analytical engines for the 6 business questions: Bullwhip, CCC, Lead-Lag, Monthly Early Warning & AI Divergence."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import optimize, stats

from tw_bullwhip.universe import TIER_ORDER


def compute_bullwhip_by_tier(
    panel: pd.DataFrame,
    panel_full_2018: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute firm-level and tier-level Bullwhip Ratios = Var(Prod YoY) / Var(COGS YoY).

    Uses unrounded firm metrics when aggregating tier medians so Python matches DuckDB SQL
    to exact precision (zero double-rounding drift). Excludes pure IP / consignment-test firms
    from DIO/CCC/bullwhip calculations consistently.
    """
    agg_source = panel_full_2018 if panel_full_2018 is not None else panel

    raw_firm_rows = []
    for (sid, name_en, name_zh, tier, tier_rank, ai_exp), grp in panel.groupby(
        ["stock_id", "name_en", "name_zh", "tier", "tier_rank", "ai_exposure"]
    ):
        g = grp.sort_values("q_end")
        valid_bw = g.dropna(subset=["prod_yoy_pct", "cogs_yoy_pct"])
        # Documented outlier cap: drops extreme >300% YoY base-effect jumps (e.g., 3661 Alchip 2026Q2-Q3)
        valid_bw = valid_bw[(valid_bw["prod_yoy_pct"].abs() < 300) & (valid_bw["cogs_yoy_pct"].abs() < 300)]

        has_physical_inv = g["dio_days"].notna().sum() >= 16 and g["inventory_ntd"].median() > 1e7
        if has_physical_inv and len(valid_bw) >= 12:
            var_prod = float(valid_bw["prod_yoy_pct"].var(ddof=1))
            var_cogs = float(valid_bw["cogs_yoy_pct"].var(ddof=1))
            bw_ratio = var_prod / var_cogs if var_cogs > 1e-6 else np.nan
        else:
            bw_ratio = np.nan

        rev_yoy_std = float(g["rev_yoy_pct"].dropna().std(ddof=1))
        dio_2021 = float(g[g["quarter"].str.startswith("2021")]["dio_days"].mean()) if has_physical_inv else np.nan
        dio_2023_peak = float(g[g["quarter"].str.startswith(("2022", "2023"))]["dio_days"].max()) if has_physical_inv else np.nan
        dio_swing = (dio_2023_peak - dio_2021) if (has_physical_inv and pd.notna(dio_2023_peak) and pd.notna(dio_2021)) else np.nan

        # Guard DIO/DPO/CCC on excluded non-physical-inventory firms consistently
        latest_dio = float(g["dio_days"].dropna().iloc[-1]) if (has_physical_inv and g["dio_days"].notna().any()) else np.nan
        latest_dso = float(g["dso_days"].dropna().iloc[-1]) if g["dso_days"].notna().any() else np.nan
        latest_dpo = float(g["dpo_days"].dropna().iloc[-1]) if (has_physical_inv and g["dpo_days"].notna().any()) else np.nan
        latest_ccc = float(g["ccc_days"].dropna().iloc[-1]) if (has_physical_inv and g["ccc_days"].notna().any()) else np.nan
        latest_gm = float(g["gross_margin_pct"].dropna().iloc[-1]) if g["gross_margin_pct"].notna().any() else np.nan

        raw_firm_rows.append(
            {
                "stock_id": sid,
                "name_en": name_en,
                "name_zh": name_zh,
                "tier": tier,
                "tier_rank": int(tier_rank),
                "ai_exposure": ai_exp,
                "has_physical_inventory": int(has_physical_inv),
                "quarters_obs": int(len(g)),
                "bullwhip_ratio": bw_ratio,
                "rev_yoy_std_pct": rev_yoy_std,
                "median_dio_days": float(g["dio_days"].median()) if has_physical_inv else np.nan,
                "dio_2021_avg": dio_2021,
                "dio_2022_23_peak": dio_2023_peak,
                "dio_swing_days": dio_swing,
                "latest_dio_days": latest_dio,
                "latest_dso_days": latest_dso,
                "latest_dpo_days": latest_dpo,
                "latest_ccc_days": latest_ccc,
                "latest_gm_pct": latest_gm,
                "latest_rev_bn_ntd": float(g["revenue_ntd"].iloc[-1] / 1e9),
            }
        )
    raw_firm_df = pd.DataFrame(raw_firm_rows)

    # Tier medians computed on UNROUNDED firm values (matches DuckDB SQL vw_tier_latest_ccc identically!)
    tier_rows = []
    for tier in TIER_ORDER:
        f_sub = raw_firm_df[(raw_firm_df["tier"] == tier) & (raw_firm_df["has_physical_inventory"] == 1)]
        p_sub = agg_source[(agg_source["tier"] == tier) & (agg_source["stock_id"].isin(f_sub["stock_id"]))]

        t_agg = (
            p_sub.dropna(subset=["cogs_ntd", "inventory_ntd", "prev_inventory_ntd"])
            .groupby(["quarter", "q_end"], as_index=False)
            .agg(
                n_firms=("stock_id", "nunique"),
                rev=("revenue_ntd", "sum"),
                cogs=("cogs_ntd", "sum"),
                inv=("inventory_ntd", "sum"),
                prev_inv=("prev_inventory_ntd", "sum"),
            )
            .sort_values("q_end")
        )
        # Keep only balanced quarters where all physical-inventory firms in the tier report (avoids 2018Q1 ASE merger jump)
        t_agg = t_agg[t_agg["n_firms"] == len(f_sub)].reset_index(drop=True)
        t_agg["prod"] = t_agg["cogs"] + (t_agg["inv"] - t_agg["prev_inv"])
        t_agg["prod_yoy"] = t_agg["prod"].pct_change(4, fill_method=None) * 100.0
        t_agg["cogs_yoy"] = t_agg["cogs"].pct_change(4, fill_method=None) * 100.0
        t_v = t_agg[t_agg["q_end"] >= "2019-01-01"].dropna(subset=["prod_yoy", "cogs_yoy"])
        agg_bw = float(t_v["prod_yoy"].var(ddof=1) / max(t_v["cogs_yoy"].var(ddof=1), 1e-6))

        tier_rows.append(
            {
                "tier": tier,
                "tier_rank": TIER_ORDER.index(tier) + 1,
                "physical_inv_firms": int(len(f_sub)),
                "median_bullwhip_ratio": round(float(f_sub["bullwhip_ratio"].median()), 3),
                "share_firms_bw_gt_1_pct": round(float((f_sub["bullwhip_ratio"] > 1.0).mean() * 100.0), 1),
                "tier_aggregate_bullwhip": round(agg_bw, 3),
                "median_rev_yoy_std_pct": round(float(f_sub["rev_yoy_std_pct"].median()), 2),
                "median_dio_days": round(float(f_sub["median_dio_days"].median()), 1),
                "median_dio_swing_days": round(float(f_sub["dio_swing_days"].median()), 1),
                "latest_median_dio_days": round(float(f_sub["latest_dio_days"].median()), 1),
                "latest_median_dso_days": round(float(f_sub["latest_dso_days"].median()), 1),
                "latest_median_dpo_days": round(float(f_sub["latest_dpo_days"].median()), 1),
                "latest_median_ccc_days": round(float(f_sub["latest_ccc_days"].median()), 1),
                "latest_median_gm_pct": round(float(f_sub["latest_gm_pct"].median()), 2),
            }
        )
    tier_df = pd.DataFrame(tier_rows)

    # Round display columns on firm_df after tier aggregation
    firm_df = raw_firm_df.copy()
    for col, dec in [
        ("bullwhip_ratio", 3), ("rev_yoy_std_pct", 2), ("median_dio_days", 1),
        ("dio_2021_avg", 1), ("dio_2022_23_peak", 1), ("dio_swing_days", 1),
        ("latest_dio_days", 1), ("latest_dso_days", 1), ("latest_dpo_days", 1),
        ("latest_ccc_days", 1), ("latest_gm_pct", 2), ("latest_rev_bn_ntd", 2),
    ]:
        firm_df[col] = firm_df[col].round(dec)
    firm_df = firm_df.sort_values(["tier_rank", "bullwhip_ratio"], ascending=[True, False]).reset_index(drop=True)
    return firm_df, tier_df


TIER_TEST_METRICS = [
    ("bullwhip_ratio", "Firm bullwhip ratio Var(Prod YoY)/Var(COGS YoY)"),
    ("dio_swing_days", "2022-23 peak DIO minus 2021 average DIO (days)"),
    ("latest_dio_days", "Latest-quarter DIO (days)"),
    ("latest_ccc_days", "Latest-quarter CCC (days)"),
]


def compute_tier_significance(firm_df: pd.DataFrame) -> pd.DataFrame:
    """Test whether firm-level metrics differ across the 5 tiers and trend with tier position.

    Reports Kruskal-Wallis (any difference across tiers), Spearman rho against tier rank
    (monotonic upstream-downstream gradient) and a two-sided Mann-Whitney U for Tier 1 vs Tier 5.
    With 6-7 firms per tier these tests have low power, so a non-significant result means the
    tier gap is not established, not that it is zero.
    """
    phys = firm_df[firm_df["has_physical_inventory"] == 1]
    rows = []
    for col, desc in TIER_TEST_METRICS:
        d = phys.dropna(subset=[col])
        groups = [d.loc[d["tier"] == t, col].to_numpy() for t in TIER_ORDER]
        kw = stats.kruskal(*groups)
        rho = stats.spearmanr(d["tier_rank"], d[col])
        mw = stats.mannwhitneyu(groups[0], groups[-1], alternative="two-sided")
        medians = [float(np.median(g)) for g in groups]
        diffs = np.diff(medians)
        rows.append(
            {
                "metric": col,
                "description": desc,
                "n_firms": int(len(d)),
                "tier_medians_t1_to_t5": " / ".join(f"{m:.2f}" for m in medians),
                "monotonic_across_tiers": bool((diffs <= 0).all() or (diffs >= 0).all()),
                "kruskal_wallis_h": round(float(kw.statistic), 3),
                "kruskal_wallis_p": round(float(kw.pvalue), 4),
                "spearman_rho_vs_tier_rank": round(float(rho.statistic), 3),
                "spearman_p": round(float(rho.pvalue), 4),
                "t1_vs_t5_mannwhitney_p": round(float(mw.pvalue), 4),
                "significant_at_5pct_kw": bool(kw.pvalue < 0.05),
            }
        )
    return pd.DataFrame(rows)


def compute_ccc_by_regime(panel: pd.DataFrame, firm_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute quarterly tier medians (incl. median_dio_yoy_delta) and 3-regime working-capital averages."""
    phys_ids = set(firm_df.loc[firm_df["has_physical_inventory"] == 1, "stock_id"])
    sub = panel[panel["stock_id"].isin(phys_ids)].copy()

    tier_q = (
        sub.groupby(["tier", "tier_rank", "quarter", "q_end"], as_index=False)
        .agg(
            median_dio=("dio_days", "median"),
            median_dio_yoy=("dio_yoy_delta_days", "median"),
            median_dso=("dso_days", "median"),
            median_dpo=("dpo_days", "median"),
            median_ccc=("ccc_days", "median"),
            median_gm=("gross_margin_pct", "median"),
            median_rev_yoy=("rev_yoy_pct", "median"),
            total_rev_bn_ntd=("revenue_ntd", lambda s: float(s.sum() / 1e9)),
            total_inv_bn_ntd=("inventory_ntd", lambda s: float(s.sum() / 1e9)),
        )
        .sort_values(["tier_rank", "q_end"])
        .reset_index(drop=True)
    )

    def _regime(q: str) -> str:
        y = int(q[:4])
        if y <= 2021:
            return "2019-2021 Pre-Glut"
        if y <= 2023:
            return "2022-2023 Inventory Glut"
        return "2024-2026 AI Boom"

    sub["regime"] = sub["quarter"].map(_regime)
    regime_ccc = (
        sub.groupby(["tier", "tier_rank", "regime"], as_index=False)
        .agg(
            median_dio=("dio_days", "median"),
            median_dso=("dso_days", "median"),
            median_dpo=("dpo_days", "median"),
            median_ccc=("ccc_days", "median"),
            median_gm=("gross_margin_pct", "median"),
        )
        .sort_values(["tier_rank", "regime"])
        .reset_index(drop=True)
    )
    for col in ["median_dio", "median_dso", "median_dpo", "median_ccc", "median_gm"]:
        regime_ccc[col] = regime_ccc[col].round(1)
    return tier_q, regime_ccc


def compute_moea_tier_lead_lag(tier_q: pd.DataFrame, moea_q: pd.DataFrame, max_lag: int = 4) -> pd.DataFrame:
    """Cross-correlate MOEA Export Orders YoY vs. each tier's Rev YoY & DIO YoY delta (using full 2019Q2+ series)."""
    rows = []
    for tier in TIER_ORDER:
        t_sub = tier_q[tier_q["tier"] == tier].sort_values("q_end").copy()
        merged = t_sub.merge(moea_q[["quarter", "eo_tech_usd_m_yoy_pct", "inv_ratio_26"]], on="quarter", how="inner")
        for lag in range(-max_lag, max_lag + 1):
            c_rev = merged["eo_tech_usd_m_yoy_pct"].corr(merged["median_rev_yoy"].shift(-lag))
            c_dio = merged["eo_tech_usd_m_yoy_pct"].corr(merged["median_dio_yoy"].shift(-lag))
            rows.append(
                {
                    "tier": tier,
                    "tier_rank": TIER_ORDER.index(tier) + 1,
                    "lag_quarters": lag,
                    "corr_moea_orders_vs_tier_rev_yoy": round(float(c_rev), 4) if pd.notna(c_rev) else np.nan,
                    "corr_moea_orders_vs_tier_dio_yoy": round(float(c_dio), 4) if pd.notna(c_dio) else np.nan,
                }
            )
    return pd.DataFrame(rows)


def _fit_l2_logistic(X: np.ndarray, y: np.ndarray, l2: float = 1.0) -> tuple[np.ndarray, float]:
    n, d = X.shape

    def loss_and_grad(params: np.ndarray):
        w, b = params[:d], params[d]
        z = np.clip(X @ w + b, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        eps = 1e-12
        loss = -np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)) + 0.5 * (l2 / n) * np.sum(w ** 2)
        diff = (p - y) / n
        grad_w = X.T @ diff + (l2 / n) * w
        grad_b = float(np.sum(diff))
        return float(loss), np.append(grad_w, grad_b)

    res = optimize.minimize(loss_and_grad, np.zeros(d + 1), jac=True, method="L-BFGS-B")
    return res.x[:d], float(res.x[d])


def _roc_auc(y_true: np.ndarray, scores: np.ndarray) -> float:
    pos = y_true == 1
    neg = y_true == 0
    n_pos, n_neg = int(pos.sum()), int(neg.sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = stats.rankdata(scores)
    return float((ranks[pos].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def _wilson_ci(successes: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Wilson score 95% interval for a binomial proportion, returned in percent."""
    if n <= 0:
        return float("nan"), float("nan")
    p_hat = successes / n
    denom = 1.0 + z ** 2 / n
    centre = (p_hat + z ** 2 / (2 * n)) / denom
    half = z * np.sqrt(p_hat * (1 - p_hat) / n + z ** 2 / (4 * n ** 2)) / denom
    return (centre - half) * 100.0, (centre + half) * 100.0


def _cluster_bootstrap_auc_ci(
    y_true: np.ndarray, scores: np.ndarray, clusters: np.ndarray, n_boot: int = 2000, seed: int = 2026
) -> tuple[float, float]:
    """95% percentile CI for ROC AUC, resampling whole firms (clusters) with replacement.

    Firm-quarters from the same company are correlated, so resampling rows would understate
    uncertainty. A fixed seed keeps the interval byte-reproducible.
    """
    rng = np.random.default_rng(seed)
    uniq = np.unique(clusters)
    idx_by_firm = {c: np.flatnonzero(clusters == c) for c in uniq}
    aucs = []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([idx_by_firm[c] for c in pick])
        a = _roc_auc(y_true[idx], scores[idx])
        if np.isfinite(a):
            aucs.append(a)
    lo, hi = np.percentile(aucs, [2.5, 97.5])
    return float(lo), float(hi)


def evaluate_monthly_revenue_early_warning(panel: pd.DataFrame, firm_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Strictly leakage-free out-of-sample test (Target quarter <= 2023Q4 train, >= 2024Q1 frozen test).

    Splitting on the TARGET outcome date (q_end for PreFiling nowcasts, next_q_end for NextQuarter forecasts)
    guarantees zero 2024Q1 outcomes leak into training quantiles, weights, or alert thresholds.

    Uncertainty is reported alongside every point estimate: a firm-cluster bootstrap 95% CI for
    test AUC and Wilson 95% CIs for alert precision (the lift CI lower bound divides the Wilson
    lower bound by the test base rate). Alert counts are small (roughly 35-75 per task), so the
    point lifts should be read together with these intervals.
    """
    phys_ids = set(firm_df.loc[firm_df["has_physical_inventory"] == 1, "stock_id"])
    df = panel[panel["stock_id"].isin(phys_ids)].sort_values(["stock_id", "q_end"]).copy()
    g = df.groupby("stock_id")
    df["next_q_end"] = g["q_end"].shift(-1)
    df["next_dio_yoy_delta"] = g["dio_yoy_delta_days"].shift(-1)
    df["next_gm_yoy_delta"] = g["gm_yoy_delta_pp"].shift(-1)

    features = ["mops_rev_yoy_pct", "mops_rev_qoq_pct", "mops_yoy_decel_pp", "mops_intra_q_slope_pct"]
    tasks = [
        ("PreFiling_Nowcast_DIO_Jump_10d", "dio_yoy_delta_days", "q_end", ">=", 10.0),
        ("PreFiling_Nowcast_GM_Drop_2pp", "gm_yoy_delta_pp", "q_end", "<=", -2.0),
        ("NextQuarter_Forecast_DIO_Jump_10d", "next_dio_yoy_delta", "next_q_end", ">=", 10.0),
        ("NextQuarter_Forecast_GM_Drop_2pp", "next_gm_yoy_delta", "next_q_end", "<=", -2.0),
    ]

    summary_rows = []
    bucket_rows = []

    for task_name, target_col, target_date_col, op, thresh in tasks:
        sub = df.dropna(subset=features + [target_col, target_date_col]).copy()
        sub["y"] = (sub[target_col] >= thresh).astype(int) if op == ">=" else (sub[target_col] <= thresh).astype(int)

        # Split strictly by TARGET outcome date so zero 2024Q1+ outcomes touch training!
        train = sub[sub[target_date_col] <= "2023-12-31"].copy()
        test = sub[sub[target_date_col] >= "2024-01-01"].copy()

        lo = train[features].quantile(0.01)
        hi = train[features].quantile(0.99)
        X_tr_raw = train[features].clip(lower=lo, upper=hi, axis=1)
        X_te_raw = test[features].clip(lower=lo, upper=hi, axis=1)
        mu = X_tr_raw.mean()
        sd = X_tr_raw.std().replace(0, 1.0)
        X_tr = ((X_tr_raw - mu) / sd).to_numpy()
        X_te = ((X_te_raw - mu) / sd).to_numpy()
        y_tr = train["y"].to_numpy()
        y_te = test["y"].to_numpy()

        w, b = _fit_l2_logistic(X_tr, y_tr, l2=5.0)
        p_tr = 1.0 / (1.0 + np.exp(-np.clip(X_tr @ w + b, -30, 30)))
        p_te = 1.0 / (1.0 + np.exp(-np.clip(X_te @ w + b, -30, 30)))

        auc_tr = _roc_auc(y_tr, p_tr)
        auc_te = _roc_auc(y_te, p_te)
        auc_lo, auc_hi = _cluster_bootstrap_auc_ci(y_te, p_te, test["stock_id"].to_numpy())

        cut = float(np.quantile(p_tr, 0.75))
        pred_alert = (p_te >= cut).astype(int)
        tp = int(((pred_alert == 1) & (y_te == 1)).sum())
        fp = int(((pred_alert == 1) & (y_te == 0)).sum())
        fn = int(((pred_alert == 0) & (y_te == 1)).sum())
        prec = tp / max(tp + fp, 1) * 100.0
        rec = tp / max(tp + fn, 1) * 100.0
        base_rate = float(y_te.mean() * 100.0)
        lift = prec / max(base_rate, 1e-6)

        simple_alert = ((test["mops_rev_yoy_pct"] < 0) & (test["mops_yoy_decel_pp"] < 0)).astype(int).to_numpy()
        s_tp = int(((simple_alert == 1) & (y_te == 1)).sum())
        s_fp = int(((simple_alert == 1) & (y_te == 0)).sum())
        s_fn = int(((simple_alert == 0) & (y_te == 1)).sum())
        s_prec = s_tp / max(s_tp + s_fp, 1) * 100.0
        s_rec = s_tp / max(s_tp + s_fn, 1) * 100.0
        m_lo, m_hi = _wilson_ci(tp, tp + fp)
        s_lo, s_hi = _wilson_ci(s_tp, s_tp + s_fp)

        summary_rows.append(
            {
                "task": task_name,
                "train_n": int(len(train)),
                "test_n": int(len(test)),
                "max_train_target_date": str(pd.Timestamp(train[target_date_col].max()).date()),
                "min_test_target_date": str(pd.Timestamp(test[target_date_col].min()).date()),
                "test_base_rate_pct": round(base_rate, 2),
                "train_roc_auc": round(auc_tr, 3),
                "test_roc_auc": round(auc_te, 3),
                "test_auc_ci95_low": round(auc_lo, 3),
                "test_auc_ci95_high": round(auc_hi, 3),
                "model_alerts_n": tp + fp,
                "model_alert_hits_n": tp,
                "model_alert_precision_pct": round(prec, 2),
                "model_precision_ci95_low_pct": round(m_lo, 2),
                "model_precision_ci95_high_pct": round(m_hi, 2),
                "model_alert_recall_pct": round(rec, 2),
                "model_precision_lift": round(lift, 2),
                "model_lift_ci95_low": round(m_lo / max(base_rate, 1e-6), 2),
                "simple_rule_alerts_n": s_tp + s_fp,
                "simple_rule_hits_n": s_tp,
                "simple_rule_precision_pct": round(s_prec, 2),
                "simple_rule_precision_ci95_low_pct": round(s_lo, 2),
                "simple_rule_precision_ci95_high_pct": round(s_hi, 2),
                "simple_rule_recall_pct": round(s_rec, 2),
                "simple_rule_lift": round(s_prec / max(base_rate, 1e-6), 2),
                "simple_rule_lift_ci95_low": round(s_lo / max(base_rate, 1e-6), 2),
            }
        )

        if task_name == "PreFiling_Nowcast_DIO_Jump_10d":
            test["rev_yoy_bucket"] = pd.cut(
                test["mops_rev_yoy_pct"],
                bins=[-1e9, -15, 0, 20, 1e9],
                labels=["Severe Contraction (<-15%)", "Mild Decline (-15% to 0%)", "Moderate Growth (0% to +20%)", "Strong Expansion (>+20%)"],
            )
            for bkt, grp in test.groupby("rev_yoy_bucket", observed=False):
                bucket_rows.append(
                    {
                        "mops_rev_yoy_bucket": str(bkt),
                        "test_obs": int(len(grp)),
                        "dio_jump_10d_rate_pct": round(float((grp["dio_yoy_delta_days"] >= 10.0).mean() * 100.0), 1),
                        "median_dio_yoy_delta_days": round(float(grp["dio_yoy_delta_days"].median()), 1),
                        "gm_drop_2pp_rate_pct": round(float((grp["gm_yoy_delta_pp"] <= -2.0).mean() * 100.0), 1),
                        "median_gm_yoy_delta_pp": round(float(grp["gm_yoy_delta_pp"].median()), 2),
                    }
                )

    return pd.DataFrame(summary_rows), pd.DataFrame(bucket_rows)


def compute_ai_divergence(panel: pd.DataFrame, firm_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Compare AI-levered vs. Broad/Mature Taiwan electronics firms across 2023 avg -> 2026 YTD."""
    phys_ids = set(firm_df.loc[firm_df["has_physical_inventory"] == 1, "stock_id"])
    sub = panel[panel["stock_id"].isin(phys_ids)].copy()

    traj = (
        sub.groupby(["ai_exposure", "quarter", "q_end"], as_index=False)
        .agg(
            median_rev_yoy_pct=("rev_yoy_pct", "median"),
            median_dio_days=("dio_days", "median"),
            median_ccc_days=("ccc_days", "median"),
            median_gm_pct=("gross_margin_pct", "median"),
            total_rev_bn_ntd=("revenue_ntd", lambda s: float(s.sum() / 1e9)),
        )
        .sort_values(["ai_exposure", "q_end"])
        .reset_index(drop=True)
    )

    f_rows = []
    for (sid, name_en, name_zh, tier, ai_exp), g in sub.groupby(["stock_id", "name_en", "name_zh", "tier", "ai_exposure"]):
        g23 = g[g["quarter"].str.startswith("2023")]
        g26 = g[g["quarter"].str.startswith("2026")]
        if g23.empty or g26.empty:
            continue
        g26_seasons = set(g26["quarter"].str[-2:])
        g23_ss = g23[g23["quarter"].str[-2:].isin(g26_seasons)]
        rev23_ss = float(g23_ss["revenue_ntd"].mean()) if not g23_ss.empty else np.nan
        rev23 = float(g23["revenue_ntd"].mean())
        rev26 = float(g26["revenue_ntd"].mean())
        dio23 = float(g23["dio_days"].mean())
        dio26 = float(g26["dio_days"].mean())
        gm23 = float(g23["gross_margin_pct"].mean())
        gm26 = float(g26["gross_margin_pct"].mean())
        ccc23 = float(g23["ccc_days"].mean())
        ccc26 = float(g26["ccc_days"].mean())
        f_rows.append(
            {
                "stock_id": sid,
                "name_en": name_en,
                "name_zh": name_zh,
                "tier": tier,
                "ai_exposure": ai_exp,
                "rev_growth_23_to_26_pct": round((rev26 / max(rev23, 1.0) - 1.0) * 100.0, 1),
                "rev_growth_same_season_pct": round((rev26 / max(rev23_ss, 1.0) - 1.0) * 100.0, 1) if pd.notna(rev23_ss) else np.nan,
                "dio_2023_avg": round(dio23, 1),
                "dio_2026_avg": round(dio26, 1),
                "dio_delta_23_to_26": round(dio26 - dio23, 1),
                "gm_delta_23_to_26_pp": round(gm26 - gm23, 2),
                "ccc_2026_avg": round(ccc26, 1),
                "ccc_delta_23_to_26": round(ccc26 - ccc23, 1),
            }
        )
    f_comp = pd.DataFrame(f_rows).sort_values("rev_growth_23_to_26_pct", ascending=False).reset_index(drop=True)

    ai_g = f_comp[f_comp["ai_exposure"] == "AI_Levered"]
    mat_g = f_comp[f_comp["ai_exposure"] == "Broad_Mature"]
    u_rev = stats.mannwhitneyu(ai_g["rev_growth_23_to_26_pct"], mat_g["rev_growth_23_to_26_pct"], alternative="two-sided")
    u_dio = stats.mannwhitneyu(ai_g["dio_2026_avg"], mat_g["dio_2026_avg"], alternative="two-sided")
    u_gm = stats.mannwhitneyu(ai_g["gm_delta_23_to_26_pp"], mat_g["gm_delta_23_to_26_pp"], alternative="two-sided")

    stats_out = {
        "ai_firms_n": int(len(ai_g)),
        "mature_firms_n": int(len(mat_g)),
        "ai_median_rev_growth_23_to_26_pct": round(float(ai_g["rev_growth_23_to_26_pct"].median()), 1),
        "mature_median_rev_growth_23_to_26_pct": round(float(mat_g["rev_growth_23_to_26_pct"].median()), 1),
        "rev_growth_mannwhitney_p": round(float(u_rev.pvalue), 5),
        "ai_median_dio_2026": round(float(ai_g["dio_2026_avg"].median()), 1),
        "mature_median_dio_2026": round(float(mat_g["dio_2026_avg"].median()), 1),
        "dio_2026_mannwhitney_p": round(float(u_dio.pvalue), 5),
        "ai_median_gm_delta_pp": round(float(ai_g["gm_delta_23_to_26_pp"].median()), 2),
        "mature_median_gm_delta_pp": round(float(mat_g["gm_delta_23_to_26_pp"].median()), 2),
        "gm_delta_mannwhitney_p": round(float(u_gm.pvalue), 5),
    }
    stats_out.update(_ai_divergence_robustness(f_comp))
    return traj, f_comp, stats_out


def _ai_divergence_robustness(f_comp: pd.DataFrame) -> dict:
    """Stress-test the AI vs Broad/Mature revenue-growth gap.

    The ai_exposure labels were assigned when the project was built (2026), i.e. with the
    outcome already visible, so the headline p-value is descriptive, not a pre-registered test.
    Three checks show how much it depends on the exact sample and labels:
      * same-season growth (2023Q1-Q3 avg vs 2026Q1-Q3 avg) removes the Q4 seasonality mismatch;
      * leave-one-firm-out p-value range;
      * share of single-firm label flips that push p above 0.05.
    """
    def _p(df: pd.DataFrame, col: str = "rev_growth_23_to_26_pct") -> float:
        a = df.loc[df["ai_exposure"] == "AI_Levered", col]
        b = df.loc[df["ai_exposure"] == "Broad_Mature", col]
        return float(stats.mannwhitneyu(a, b, alternative="two-sided").pvalue)

    ss = f_comp.dropna(subset=["rev_growth_same_season_pct"])
    loo = [_p(f_comp.drop(index=i)) for i in f_comp.index]
    flip_p = []
    for i in f_comp.index:
        flipped = f_comp.copy()
        flipped.loc[i, "ai_exposure"] = "Broad_Mature" if flipped.loc[i, "ai_exposure"] == "AI_Levered" else "AI_Levered"
        flip_p.append(_p(flipped))
    flip_p = np.array(flip_p)
    return {
        "classification_note": "ai_exposure labels assigned ex post (2026), not pre-registered",
        "same_season_ai_median_rev_growth_pct": round(float(ss.loc[ss["ai_exposure"] == "AI_Levered", "rev_growth_same_season_pct"].median()), 1),
        "same_season_mature_median_rev_growth_pct": round(float(ss.loc[ss["ai_exposure"] == "Broad_Mature", "rev_growth_same_season_pct"].median()), 1),
        "same_season_mannwhitney_p": round(_p(ss, "rev_growth_same_season_pct"), 5),
        "leave_one_out_p_min": round(float(min(loo)), 5),
        "leave_one_out_p_max": round(float(max(loo)), 5),
        "single_label_flip_share_p_above_005_pct": round(float((flip_p > 0.05).mean() * 100.0), 1),
    }
