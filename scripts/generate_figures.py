"""Generate 6 publication-grade figures (300 DPI) for Project B — zero tofu, zero overlapping labels, dynamic KPIs."""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "figures"
KPIS_PATH = ROOT / "data" / "processed" / "summary_kpis.json"

NAVY = "#1D4E89"
BLUE = "#2B7BBA"
TEAL = "#0F766E"
AMBER = "#D97706"
RED = "#B91C1C"
PURPLE = "#6D28D9"
SLATE = "#64748B"

TIER_SHORT = {
    "T1_IC_Design": "T1: IC Design",
    "T2_Foundry_Memory": "T2: Foundry & Mem",
    "T3_OSAT_Equip": "T3: OSAT & Equip",
    "T4_PCB_Components": "T4: PCB & Comp.",
    "T5_ODM_EMS_IPC": "T5: ODM / EMS",
}
TIER_COLORS = {
    "T1_IC_Design": RED,
    "T2_Foundry_Memory": NAVY,
    "T3_OSAT_Equip": PURPLE,
    "T4_PCB_Components": AMBER,
    "T5_ODM_EMS_IPC": TEAL,
}


def _style():
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CBD5E1",
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linewidth": 0.7,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "font.family": ["DejaVu Sans", "Segoe UI", "Arial", "sans-serif"],
            "font.size": 10,
            "axes.titlesize": 11.2,
            "axes.titleweight": "bold",
            "legend.frameon": True,
            "legend.facecolor": "white",
            "legend.edgecolor": "#E2E8F0",
        }
    )


def fig_01_bullwhip(kpis: dict) -> Path:
    tiers = pd.read_csv(TABLES / "03_tier_bullwhip_ccc_summary.csv").sort_values("tier_rank")
    labels = [TIER_SHORT[t] for t in tiers["tier"]]
    x = np.arange(len(tiers))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.9))
    w = 0.35
    b1 = ax1.bar(x - w / 2, tiers["median_bullwhip_ratio"], width=w, color=NAVY, label="Firm Median Bullwhip Ratio")
    b2 = ax1.bar(x + w / 2, tiers["tier_aggregate_bullwhip"], width=w, color=AMBER, alpha=0.9, label="Tier-Aggregate Bullwhip Ratio")
    ax1.axhline(1.0, color=RED, ls="--", lw=1.2, label="1.0 = No Amplification")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, rotation=15, ha="right")
    ax1.set_ylabel("Var(Implied Production YoY) / Var(COGS YoY)")
    bw_t = kpis["tier_significance"]["bullwhip_ratio"]
    ax1.set_title(
        f"Bullwhip > 1.0 in {kpis['bullwhip']['share_firms_bw_gt_1_pct']:.1f}% of Firms\n"
        f"Tier Gap Not Significant (KW p={bw_t['kruskal_wallis_p']:.2f})"
    )
    ax1.legend(loc="upper right", fontsize=8.4)
    for grp in (b1, b2):
        for b in grp:
            h = b.get_height()
            ax1.text(b.get_x() + b.get_width() / 2, h + 0.05, f"{h:.2f}", ha="center", va="bottom", fontsize=8.2, weight="bold")
    ax1.set_ylim(0, max(tiers["tier_aggregate_bullwhip"].max(), tiers["median_bullwhip_ratio"].max()) * 1.2)

    cols = [TIER_COLORS[t] for t in tiers["tier"]]
    bars = ax2.bar(x, tiers["median_dio_swing_days"], color=cols, width=0.55)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=15, ha="right")
    ax2.set_ylabel("2022–2023 Peak DIO Minus 2021 Avg (Days)")
    sw_t = kpis["tier_significance"]["dio_swing_days"]
    ax2.set_title(
        f"2022–23 DIO Swing Falls Tier by Tier\n(Spearman ρ={sw_t['spearman_rho_vs_tier_rank']:.2f}, "
        f"p={sw_t['spearman_p']:.4f})"
    )
    for b in bars:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width() / 2, h + 1.8, f"+{h:.1f}d", ha="center", va="bottom", fontsize=9.0, weight="bold")
    ax2.set_ylim(0, tiers["median_dio_swing_days"].max() * 1.2)

    fig.tight_layout()
    out = FIGURES / "01_bullwhip_by_tier.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def fig_02_ccc_and_dio(kpis: dict) -> Path:
    tiers = pd.read_csv(TABLES / "03_tier_bullwhip_ccc_summary.csv").sort_values("tier_rank")
    tq = pd.read_csv(TABLES / "04_tier_quarterly_trajectory.csv", parse_dates=["q_end"])
    latest_q = kpis["universe"]["latest_quarter"]
    hi_ccc = kpis["working_capital_latest"]["highest_ccc_days"]
    lo_ccc = kpis["working_capital_latest"]["lowest_ccc_days"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.0), gridspec_kw={"width_ratios": [1.0, 1.2]})
    x = np.arange(len(tiers))
    labels = [TIER_SHORT[t] for t in tiers["tier"]]

    ax1.bar(x, tiers["latest_median_dio_days"], width=0.52, color=NAVY, label="DIO (+Inventory Days)")
    ax1.bar(x, tiers["latest_median_dso_days"], bottom=tiers["latest_median_dio_days"], width=0.52, color=BLUE, alpha=0.85, label="DSO (+Receivable Days)")
    ax1.bar(x, -tiers["latest_median_dpo_days"], width=0.52, color=TEAL, alpha=0.85, label="−DPO (Supplier Credit)")
    ax1.plot(x, tiers["latest_median_ccc_days"], color=RED, marker="D", markersize=7, lw=2.0, label="Net CCC (Days)", zorder=5)
    ax1.axhline(0, color="#475569", lw=1.0)
    for i, r in enumerate(tiers.itertuples()):
        ax1.text(
            i,
            r.latest_median_ccc_days + 9.0,
            f"CCC {r.latest_median_ccc_days:.0f}d",
            ha="center",
            va="bottom",
            fontsize=8.0,
            weight="bold",
            color=RED,
            bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": RED, "lw": 0.8, "alpha": 0.95},
            zorder=6,
        )
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, rotation=15, ha="right")
    ax1.set_ylabel(f"Days ({latest_q} Tier Medians)")
    ax1.set_title(f"Working Capital Burden ({latest_q}): Fabs {hi_ccc:.0f}d vs. ODMs {lo_ccc:.0f}d")
    ax1.set_ylim(-95, 175)
    ax1.legend(loc="lower left", fontsize=7.8, ncol=2)

    for tier in tiers["tier"]:
        sub = tq[tq["tier"] == tier].sort_values("q_end")
        ax2.plot(sub["q_end"], sub["median_dio"], color=TIER_COLORS[tier], lw=2.1, label=TIER_SHORT[tier])
    ax2.axvspan(pd.Timestamp("2022-04-01"), pd.Timestamp("2023-09-30"), color="#FEF2F2", alpha=0.85, zorder=0)
    ax2.text(pd.Timestamp("2022-12-31"), 151, "2022–23 Glut", color=RED, fontsize=8.6, ha="center", weight="bold")
    ax2.set_ylabel("Tier Median DIO (Days)")
    ax2.set_xlabel(f"Quarter (Real MOPS IFRS Filings, 2019Q1–{latest_q})")
    ax2.set_title("Quarterly Median DIO Trajectory Across All 5 Tiers")
    ax2.set_ylim(25, 162)
    ax2.legend(loc="upper right", fontsize=8.2)
    ax2.xaxis.set_major_locator(mdates.YearLocator())
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout()
    out = FIGURES / "02_ccc_working_capital_structure.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def fig_03_lead_lag() -> Path:
    ll = pd.read_csv(TABLES / "06_moea_tier_lead_lag.csv")
    lags = sorted(ll["lag_quarters"].unique())
    tier_order = ["T1_IC_Design", "T2_Foundry_Memory", "T3_OSAT_Equip", "T4_PCB_Components", "T5_ODM_EMS_IPC"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.7))
    for ax, col, title, cmap in [
        (ax1, "corr_moea_orders_vs_tier_rev_yoy", "MOEA Tech Orders YoY vs. Tier Revenue YoY\n(Positive Lag = Orders Lead Tier)", "RdBu_r"),
        (ax2, "corr_moea_orders_vs_tier_dio_yoy", "MOEA Tech Orders YoY vs. Tier DIO YoY Delta\n(Negative = Order Slump Precedes DIO Spike)", "RdBu_r"),
    ]:
        piv = ll.pivot(index="tier", columns="lag_quarters", values=col).reindex(tier_order)
        im = ax.imshow(piv.to_numpy(), cmap=cmap, vmin=-0.85, vmax=0.85, aspect="auto")
        ax.set_xticks(np.arange(len(lags)))
        ax.set_xticklabels([f"{l:+d}Q" for l in lags], fontsize=8.5)
        ax.set_yticks(np.arange(len(tier_order)))
        ax.set_yticklabels([TIER_SHORT[t] for t in tier_order], fontsize=9.0)
        ax.set_xlabel("Lag k (Quarters: MOEA at t vs. Tier at t + k)")
        ax.set_title(title)
        ax.grid(False)
        for i in range(len(tier_order)):
            for j in range(len(lags)):
                v = piv.iloc[i, j]
                if pd.notna(v):
                    txt_col = "white" if abs(v) > 0.48 else "#1E293B"
                    ax.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=8.0, weight="bold", color=txt_col)
        fig.colorbar(im, ax=ax, fraction=0.042, pad=0.03)

    fig.tight_layout()
    out = FIGURES / "03_moea_tier_lead_lag.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def fig_04_early_warning(kpis: dict) -> Path:
    ew = pd.read_csv(TABLES / "07_monthly_rev_early_warning_oos.csv")
    bkt = pd.read_csv(TABLES / "08_monthly_rev_signal_buckets.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.9))
    x = np.arange(len(bkt))
    w = 0.36
    b1 = ax1.bar(x - w / 2, bkt["dio_jump_10d_rate_pct"], width=w, color=RED, alpha=0.88, label="DIO Jump ≥ +10d Rate (%)")
    b2 = ax1.bar(x + w / 2, bkt["gm_drop_2pp_rate_pct"], width=w, color=AMBER, alpha=0.90, label="GM Drop ≤ −2pp Rate (%)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Severe Drop\n(<−15%)", "Mild Decline\n(−15% to 0%)", "Moderate\n(0% to +20%)", "Strong Boom\n(>+20%)"], fontsize=8.8)
    ax1.set_ylabel("Incidence Rate in Frozen Test Set (2024–2026, %)")
    ax1.set_title("MOPS Monthly Revenue Buckets vs. Quarterly DIO & GM Risk")
    ax1.legend(loc="upper right", fontsize=8.4)
    for grp in (b1, b2):
        for b in grp:
            h = b.get_height()
            ax1.text(b.get_x() + b.get_width() / 2, h + 1.0, f"{h:.0f}%", ha="center", va="bottom", fontsize=8.3, weight="bold")
    ax1.set_ylim(0, max(bkt["dio_jump_10d_rate_pct"].max(), bkt["gm_drop_2pp_rate_pct"].max()) * 1.24)

    t_labels = ["Pre-Filing\nDIO +10d", "Pre-Filing\nGM −2pp", "Next-Q\nDIO +10d", "Next-Q\nGM −2pp"]
    tx = np.arange(len(ew))
    w2 = 0.26
    ax2.bar(tx - w2, ew["test_base_rate_pct"], width=w2, color=SLATE, alpha=0.75, label="Base Rate (%)")
    m_err = [ew["model_alert_precision_pct"] - ew["model_precision_ci95_low_pct"], ew["model_precision_ci95_high_pct"] - ew["model_alert_precision_pct"]]
    s_err = [ew["simple_rule_precision_pct"] - ew["simple_rule_precision_ci95_low_pct"], ew["simple_rule_precision_ci95_high_pct"] - ew["simple_rule_precision_pct"]]
    ax2.bar(tx, ew["model_alert_precision_pct"], width=w2, color=NAVY, label="L2 Logistic Alert Precision (%)",
            yerr=m_err, error_kw={"ecolor": "#475569", "capsize": 3, "lw": 1.0})
    ax2.bar(tx + w2, ew["simple_rule_precision_pct"], width=w2, color=TEAL, label="Simple Rule (YoY<0 & Decel) (%)",
            yerr=s_err, error_kw={"ecolor": "#475569", "capsize": 3, "lw": 1.0})
    ax2.set_xticks(tx)
    ax2.set_xticklabels(t_labels, fontsize=8.8)
    ax2.set_ylabel("Out-of-Sample Precision (%)")
    ax2.set_title(
        f"OOS Alert Precision ± Wilson 95% CI\n(AUC {ew['test_roc_auc'].min():.3f}–{ew['test_roc_auc'].max():.3f}; "
        "AUC CIs Include 0.5)"
    )
    ax2.legend(loc="upper right", fontsize=7.9)
    for i, r in enumerate(ew.itertuples()):
        ax2.text(i, r.model_precision_ci95_high_pct + 0.9, f"{r.model_precision_lift:.1f}×", ha="center", va="bottom", fontsize=8.2, color=NAVY, weight="bold")
        ax2.text(i + w2, r.simple_rule_precision_ci95_high_pct + 0.9, f"{r.simple_rule_lift:.1f}×", ha="center", va="bottom", fontsize=8.0, color=TEAL, weight="bold")
    ax2.set_ylim(0, max(ew["model_precision_ci95_high_pct"].max(), ew["simple_rule_precision_ci95_high_pct"].max()) * 1.3)

    fig.tight_layout()
    out = FIGURES / "04_monthly_rev_early_warning.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def fig_05_ai_divergence(kpis: dict) -> Path:
    traj = pd.read_csv(TABLES / "09_ai_divergence_trajectory.csv", parse_dates=["q_end"])
    firms = pd.read_csv(TABLES / "10_ai_divergence_firms.csv", dtype={"stock_id": str})
    ai = kpis["ai_divergence"]
    latest_q = kpis["universe"]["latest_quarter"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.2), gridspec_kw={"width_ratios": [1.18, 1.0], "wspace": 0.24})

    pick = pd.concat([firms.head(10), firms.tail(6)], ignore_index=True)
    y = np.arange(len(pick))
    cols = [NAVY if e == "AI_Levered" else AMBER for e in pick["ai_exposure"]]
    bars = ax1.barh(y, pick["rev_growth_23_to_26_pct"], color=cols, height=0.68)
    ax1.axvline(0, color="#475569", lw=0.9)
    ax1.set_yticks(y)
    ax1.set_yticklabels([f"{r.stock_id} {r.name_en}" for r in pick.itertuples()], fontsize=8.4)
    ax1.invert_yaxis()
    ax1.set_xlabel("Quarterly Revenue Growth: 2023 Avg → 2026 YTD (%)")
    ax1.set_title(
        f"AI-Labelled +{ai['ai_median_rev_growth_23_to_26_pct']:.1f}% vs. Mature +{ai['mature_median_rev_growth_23_to_26_pct']:.1f}% "
        "\n" f"(Mann-Whitney p={ai['rev_growth_mannwhitney_p']:.3f}; Labels Set Ex Post)"
    )
    for b in bars:
        w_val = b.get_width()
        dx = 12 if w_val >= 0 else -12
        ha = "left" if w_val >= 0 else "right"
        ax1.text(w_val + dx, b.get_y() + b.get_height() / 2, f"{w_val:+.0f}%", va="center", ha=ha, fontsize=7.9, weight="bold")
    ax1.set_xlim(-165, pick["rev_growth_23_to_26_pct"].max() * 1.18)
    ax1.legend(
        handles=[
            Patch(color=NAVY, label=f"AI-Levered (n={ai['ai_firms_n']})"),
            Patch(color=AMBER, label=f"Broad / Mature (n={ai['mature_firms_n']})"),
        ],
        loc="lower right",
        fontsize=8.3,
    )

    for grp_name, col, lbl in [("AI_Levered", NAVY, "AI-Levered Median DIO"), ("Broad_Mature", AMBER, "Broad / Mature Median DIO")]:
        sub = traj[traj["ai_exposure"] == grp_name].sort_values("q_end")
        ax2.plot(sub["q_end"], sub["median_dio_days"], color=col, lw=2.4, label=lbl)
    ax2.set_ylabel("Median DIO (Days)")
    ax2.set_xlabel(f"Quarter (2019Q1–{latest_q})")
    ax2.set_title(f"Median DIO Split (2026 YTD: {ai['ai_median_dio_2026']:.1f}d vs. {ai['mature_median_dio_2026']:.1f}d)")
    ax2.set_ylim(38, 124)
    ax2.legend(loc="upper left", fontsize=8.5)
    ax2.xaxis.set_major_locator(mdates.YearLocator())
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout()
    out = FIGURES / "05_ai_divergence_2023_2026.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def fig_06_firm_map(kpis: dict) -> Path:
    firms = pd.read_csv(TABLES / "02_firm_bullwhip_ccc_scorecard.csv", dtype={"stock_id": str})
    phys = firms[firms["has_physical_inventory"] == 1].dropna(subset=["latest_ccc_days", "latest_gm_pct"]).copy()
    latest_q = kpis["universe"]["latest_quarter"]

    fig, ax = plt.subplots(figsize=(11.0, 5.6))
    for tier, col in TIER_COLORS.items():
        sub = phys[phys["tier"] == tier]
        sizes = np.clip(np.sqrt(sub["latest_rev_bn_ntd"].clip(lower=1.0)) * 22, 40, 420)
        ax.scatter(sub["latest_ccc_days"], sub["latest_gm_pct"], s=sizes, c=col, alpha=0.82, edgecolors="white", lw=0.9, label=TIER_SHORT[tier])

    callouts = {
        "2330": ("TSMC", (8, 2.5)),
        "2454": ("MediaTek", (8, 3.0)),
        "5274": ("ASPEED", (-14, -5.5)),
        "2317": ("Hon Hai", (8, 4.0)),
        "6669": ("Wiwynn", (-16, 4.5)),
        "3711": ("ASE", (8, -4.5)),
        "2308": ("Delta", (8, 2.5)),
        "2395": ("Advantech", (8, 2.5)),
        "8021": ("Topoint", (-10, -6.5)),
        "2408": ("Nanya Tech", (-26, -4.5)),
        "2337": ("Macronix", (-22, -5.0)),
    }
    for r in phys.itertuples():
        if str(r.stock_id) in callouts:
            lbl, (dx, dy) = callouts[str(r.stock_id)]
            ax.annotate(
                f"{lbl} ({r.stock_id})",
                xy=(r.latest_ccc_days, r.latest_gm_pct),
                xytext=(r.latest_ccc_days + dx, r.latest_gm_pct + dy),
                arrowprops={"arrowstyle": "-", "color": "#475569", "lw": 0.7, "alpha": 0.7},
                fontsize=8.1,
                weight="bold",
                color="#1E293B",
            )

    ax.axvline(phys["latest_ccc_days"].median(), color=SLATE, ls="--", lw=1.0, alpha=0.7)
    ax.axhline(phys["latest_gm_pct"].median(), color=SLATE, ls="--", lw=1.0, alpha=0.7)
    ax.set_xlabel(f"Latest Cash Conversion Cycle — CCC (Days, {latest_q}; Lower = Faster Cash)")
    ax.set_ylabel(f"Latest Gross Margin (%, {latest_q})")
    ax.set_ylim(0, phys["latest_gm_pct"].max() + 8.5)
    ax.set_title(f"Taiwan Electronics Supply Chain Map: Working-Capital Velocity vs. Margin Power (n={len(phys)}, size = Rev)")
    ax.legend(loc="upper right", title="Supply Chain Tier", fontsize=8.4)
    fig.tight_layout()
    out = FIGURES / "06_firm_ccc_vs_margin_map.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def generate_all() -> list[Path]:
    _style()
    FIGURES.mkdir(parents=True, exist_ok=True)
    kpis = json.loads(KPIS_PATH.read_text(encoding="utf-8"))
    paths = [
        fig_01_bullwhip(kpis),
        fig_02_ccc_and_dio(kpis),
        fig_03_lead_lag(),
        fig_04_early_warning(kpis),
        fig_05_ai_divergence(kpis),
        fig_06_firm_map(kpis),
    ]
    for p in paths:
        print(f"Saved {p.relative_to(ROOT)} ({p.stat().st_size:,} bytes)")
    return paths


if __name__ == "__main__":
    generate_all()
