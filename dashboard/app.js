/* Taiwan Semiconductor & Electronics Supply Chain Bullwhip & CCC Benchmark
   Zero external CDN dependencies — pure responsive SVG + live filters + full EN/繁中 i18n + WCAG AA contrast. */
(function () {
  "use strict";

  const TIER_EN = {
    T1_IC_Design: "T1: IC Design",
    T2_Foundry_Memory: "T2: Foundry & Mem",
    T3_OSAT_Equip: "T3: OSAT & Equip",
    T4_PCB_Components: "T4: PCB & Comp.",
    T5_ODM_EMS_IPC: "T5: ODM / EMS",
  };
  const TIER_ZH = {
    T1_IC_Design: "T1 IC 設計",
    T2_Foundry_Memory: "T2 晶圓代工/記憶體",
    T3_OSAT_Equip: "T3 封測與設備",
    T4_PCB_Components: "T4 載板/PCB/零組件",
    T5_ODM_EMS_IPC: "T5 系統代工/IPC",
  };
  const REGIME_ZH = {
    "2019-2021 Pre-Glut": "2019–21 榮景前",
    "2022-2023 Inventory Glut": "2022–23 庫存修正",
    "2024-2026 AI Boom": "2024–26 AI 成長",
  };
  const TASK_ZH = {
    PreFiling_Nowcast_DIO_Jump_10d: "季報前即時預警：DIO 跳升 ≥10天",
    PreFiling_Nowcast_GM_Drop_2pp: "季報前即時預警：毛利率下滑 ≥2pp",
    NextQuarter_Forecast_DIO_Jump_10d: "下季領先預測：DIO 跳升 ≥10天",
    NextQuarter_Forecast_GM_Drop_2pp: "下季領先預測：毛利率下滑 ≥2pp",
  };

  const I18N = {
    en: {
      eyebrow: "100% Real Official TWSE · TPEx · MOPS · MOEA Data (2019–2026)",
      title: "Taiwan Semiconductor & Electronics Supply Chain Bullwhip & CCC Benchmark",
      lede: "35 flagship Taiwanese listed & OTC companies across 5 supply-chain tiers (IC Design → Foundry/Memory → OSAT/Equip → PCB/Components → ODM/EMS): real empirical bullwhip amplification, Cash Conversion Cycle (DIO/DSO/DPO), out-of-sample monthly revenue (月營收) early-warning tests, and 2024–2026 AI divergence.",
      themeBtn: "Dark mode",
      themeBtnLight: "Light mode",
      navBw: "1. 5-Tier Bullwhip",
      navCcc: "2. Working Capital (CCC)",
      navEw: "3. Monthly Revenue Signal",
      navAi: "4. AI Divergence",
      navFirms: "5. 35-Firm Explorer",
      hBw: "1. Empirical Bullwhip Across 5 Taiwan Supply Chain Tiers (2019–2026)",
      cBwRatio: "Bullwhip Ratio: Var(Implied Production YoY) / Var(COGS YoY)",
      cDioSwing: "2022–2023 Inventory Glut Swing (Peak DIO − 2021 Avg, Days)",
      hCcc: "2. Working-Capital Burden (CCC = DIO + DSO − DPO) & DIO Trajectory",
      lblRegime: "Regime:",
      reg1: "2019–21 Pre-Glut",
      reg2: "2022–23 Glut",
      reg3: "2024–26 AI Boom",
      cDioTraj: "Quarterly Median DIO Trajectory",
      hEw: "3. Monthly Revenue (月營收) Early-Warning Test (Frozen Out-of-Sample 2024–2026)",
      cEwBkt: "Frozen Test Incidence by Monthly Revenue YoY Bucket",
      cEwTable: "Out-of-Sample Model vs. Simple Rule Performance",
      hAi: "4. The 2024–2026 AI Divergence (AI-Levered vs. Broad/Mature)",
      cAiRev: "Top & Bottom Firms by Revenue Growth (2023 Avg → 2026 YTD)",
      cAiDio: "Median DIO Trajectory: AI-Levered vs. Broad/Mature",
      lblTier: "Tier:",
      lblAi: "Exposure:",
      lblSearch: "Search:",
      searchPh: "2330, TSMC, Advantech...",
      footText: "100% real public data: MOPS IFRS quarterly filings & monthly revenue (via FinMind), direct TWSE OpenAPI cross-check, and MOEA Department of Statistics (16361, 16362, 16367, 16368). Reconciled in Python & DuckDB SQL.",
    },
    zh: {
      eyebrow: "100% 台灣官方真實公開資料 · 證交所 · 櫃買 · 公開資訊觀測站 · 經濟部 (2019–2026)",
      title: "台灣半導體與電子業供應鏈長鞭效應、週轉天數 (CCC) 與月營收預警基準",
      lede: "涵蓋台灣 35 家上市櫃代表企業、橫跨五大供應鏈層級（IC設計 → 晶圓代工/記憶體 → 封測/設備 → 載板/PCB/零組件 → 系統代工/工業電腦）：實證長鞭放大係數、現金轉換週期 (DIO/DSO/DPO)、樣本外月營收預警檢定，以及 2024–2026 AI 兩速分化。",
      themeBtn: "深色模式",
      themeBtnLight: "淺色模式",
      navBw: "1. 五層長鞭效應",
      navCcc: "2. 營運資金 CCC",
      navEw: "3. 月營收預警檢定",
      navAi: "4. AI 產業分化",
      navFirms: "5. 35家企業查詢",
      hBw: "1. 台灣電子業五大供應鏈層級實證長鞭效應 (2019–2026)",
      cBwRatio: "長鞭係數：Var(推估產出 YoY) / Var(營業成本 YoY)",
      cDioSwing: "2022–2023 庫存去化風暴幅度（高峰 DIO − 2021 均值，天）",
      hCcc: "2. 營運資金負擔結構（CCC = DIO + DSO − DPO）與存貨週轉走勢",
      lblRegime: "景氣階段：",
      reg1: "2019–21 榮景前",
      reg2: "2022–23 庫存修正",
      reg3: "2024–26 AI 成長",
      cDioTraj: "五層級每季中位數存貨週轉天數 DIO 走勢",
      hEw: "3. 台灣月營收 (月報) 能否提前預警季報庫存暴增與毛利下滑？（樣本外 2024–2026）",
      cEwBkt: "樣本外月營收年增區間 vs. DIO 跳升與毛利下滑發生率",
      cEwTable: "樣本外模型 vs. 簡易規則績效對照（2019–2023 訓練 / 2024–2026 凍結測試）",
      hAi: "4. 2024–2026 兩速景氣：AI 受惠股 vs. 傳統成熟製程/消費電子",
      cAiRev: "2023 均值 → 2026 YTD 季度營收成長率最高與最低企業",
      cAiDio: "中位數 DIO 走勢對比：AI 受惠 vs. 一般成熟",
      lblTier: "供應鏈層級：",
      lblAi: "AI 曝險：",
      lblSearch: "搜尋代號/名稱：",
      searchPh: "2330、台積電、研華...",
      footText: "100% 真實公開資料：公開資訊觀測站 IFRS 季報與月營收（經 FinMind）、證交所 OpenAPI 直接勾稽、經濟部統計處開放資料（16361/16362/16367/16368），Python 與 DuckDB SQL 雙重驗證。",
    },
  };

  let state = {
    lang: "en",
    theme: "light",
    regime: "2024-2026 AI Boom",
    tierFilter: "ALL",
    aiFilter: "ALL",
    search: "",
    data: null,
  };

  const esc = (s) =>
    String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  const cssVar = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const tierLabel = (t) => (state.lang === "zh" ? TIER_ZH[t] || t : TIER_EN[t] || t);
  const regimeLabel = (r) => (state.lang === "zh" ? REGIME_ZH[r] || r : r);
  const tierColor = (t) => ({
    T1_IC_Design: cssVar("--red"),
    T2_Foundry_Memory: cssVar("--accent"),
    T3_OSAT_Equip: cssVar("--purple"),
    T4_PCB_Components: cssVar("--amber"),
    T5_ODM_EMS_IPC: cssVar("--teal"),
  }[t] || cssVar("--accent"));

  function populateSelectOptions() {
    const zh = state.lang === "zh";
    const tSel = document.getElementById("filter-tier");
    const curT = state.tierFilter;
    tSel.innerHTML = [
      ["ALL", zh ? "全部 5 個層級" : "All 5 Tiers"],
      ...state.data.tiers.map((t) => [t.tier, tierLabel(t.tier)]),
    ].map(([val, lbl]) => `<option value="${esc(val)}">${esc(lbl)}</option>`).join("");
    tSel.value = curT;

    const aSel = document.getElementById("filter-ai");
    const curA = state.aiFilter;
    aSel.innerHTML = [
      ["ALL", zh ? "全部" : "All"],
      ["AI_Levered", zh ? "AI 受惠" : "AI-Levered"],
      ["Broad_Mature", zh ? "一般 / 成熟" : "Broad / Mature"],
    ].map(([val, lbl]) => `<option value="${esc(val)}">${esc(lbl)}</option>`).join("");
    aSel.value = curA;

    document.getElementById("filter-search").placeholder = I18N[state.lang].searchPh;
  }

  function applyI18n() {
    const dict = I18N[state.lang];
    const k = state.data.kpis;
    document.documentElement.lang = state.lang === "zh" ? "zh-Hant" : "en";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (dict[key]) el.textContent = dict[key];
    });
    const tBtn = document.getElementById("btn-theme");
    tBtn.textContent = state.theme === "dark" ? dict.themeBtnLight : dict.themeBtn;
    tBtn.setAttribute("aria-pressed", String(state.theme === "dark"));
    document.getElementById("btn-en").setAttribute("aria-pressed", String(state.lang === "en"));
    document.getElementById("btn-zh").setAttribute("aria-pressed", String(state.lang === "zh"));

    document.getElementById("dio-traj-title").textContent =
      `${dict.cDioTraj} (${k.universe.quarters_range.replace(" to ", "–")})`;
    document.getElementById("firms-heading").textContent = state.lang === "zh"
      ? `5. ${k.universe.total_companies} 家上市櫃企業供應鏈評分卡互動查詢 (${k.universe.latest_quarter})`
      : `5. Interactive ${k.universe.total_companies}-Company Scorecard Explorer (${k.universe.latest_quarter})`;
    populateSelectOptions();
  }

  function renderKpis() {
    const k = state.data.kpis;
    const zh = state.lang === "zh";
    const tHiCcc = tierLabel(k.working_capital_latest.highest_ccc_tier);
    const tLoCcc = tierLabel(k.working_capital_latest.lowest_ccc_tier);
    const ts = k.tier_significance;
    const ew = k.early_warning_oos;
    const tierRows = state.data.tiers;
    const swT1 = tierRows.find((t) => t.tier === "T1_IC_Design").median_dio_swing_days;
    const swT5 = tierRows.find((t) => t.tier === "T5_ODM_EMS_IPC").median_dio_swing_days;

    const cards = [
      {
        label: zh ? "長鞭放大企業比例 (>1.0)" : "Firms Amplifying Demand (BW > 1.0)",
        value: `${k.bullwhip.share_firms_bw_gt_1_pct.toFixed(1)}%`,
        sub: zh
          ? `${k.bullwhip.firms_with_bullwhip_gt_1} / ${k.universe.physical_inventory_companies} 家 · 中位數 ${k.bullwhip.overall_median_bullwhip.toFixed(2)}`
          : `${k.bullwhip.firms_with_bullwhip_gt_1} of ${k.universe.physical_inventory_companies} firms · median ${k.bullwhip.overall_median_bullwhip.toFixed(2)}`,
        cls: "alert",
      },
      {
        label: zh ? "2022–23 DIO 擺幅：IC 設計 vs 系統代工" : "2022–23 DIO Swing: IC Design vs. ODM/EMS",
        value: `+${swT1.toFixed(0)}d vs +${swT5.toFixed(1)}d`,
        sub: zh
          ? `逐層遞減 Spearman p = ${ts.dio_swing_days.spearman_p.toFixed(4)}；長鞭係數層級差異不顯著 (p = ${ts.bullwhip_ratio.kruskal_wallis_p.toFixed(2)})`
          : `Falls tier by tier, Spearman p = ${ts.dio_swing_days.spearman_p.toFixed(4)}; bullwhip tier gap n.s. (p = ${ts.bullwhip_ratio.kruskal_wallis_p.toFixed(2)})`,
        cls: "alert",
      },
      {
        label: zh ? `最重 vs 最輕 CCC (${k.universe.latest_quarter})` : `Heaviest vs. Leanest CCC (${k.universe.latest_quarter})`,
        value: `${k.working_capital_latest.highest_ccc_days.toFixed(0)}d vs ${k.working_capital_latest.lowest_ccc_days.toFixed(0)}d`,
        sub: `${tHiCcc} vs. ${tLoCcc}`,
        cls: "",
      },
      {
        label: zh ? "月營收提前預警 DIO 跳升倍率" : "Monthly Rev Pre-Filing DIO Alert Lift",
        value: `${ew.prefiling_dio_lift.toFixed(2)}×`,
        sub: zh
          ? `命中 ${ew.prefiling_dio_alert_hits}，倍率 95% 下限 ${ew.prefiling_dio_lift_ci95_low.toFixed(2)}×；AUC ${ew.prefiling_dio_auc.toFixed(3)} [${ew.prefiling_dio_auc_ci95[0].toFixed(2)}–${ew.prefiling_dio_auc_ci95[1].toFixed(2)}]`
          : `${ew.prefiling_dio_alert_hits} alerts hit, lift 95% low ${ew.prefiling_dio_lift_ci95_low.toFixed(2)}×; AUC ${ew.prefiling_dio_auc.toFixed(3)} [${ew.prefiling_dio_auc_ci95[0].toFixed(2)}–${ew.prefiling_dio_auc_ci95[1].toFixed(2)}]`,
        cls: "",
      },
      {
        label: zh ? "AI 兩速分化 (2023→2026 營收)" : "AI vs. Mature Rev Growth (2023→26)",
        value: `+${k.ai_divergence.ai_median_rev_growth_23_to_26_pct.toFixed(1)}% vs +${k.ai_divergence.mature_median_rev_growth_23_to_26_pct.toFixed(1)}%`,
        sub: zh
          ? `Mann-Whitney p = ${k.ai_divergence.rev_growth_mannwhitney_p.toFixed(3)}；分組為事後標註，單一改標 ${k.ai_divergence.single_label_flip_share_p_above_005_pct.toFixed(0)}% 情況 p > 0.05`
          : `Mann-Whitney p = ${k.ai_divergence.rev_growth_mannwhitney_p.toFixed(3)}; labels set ex post, ${k.ai_divergence.single_label_flip_share_p_above_005_pct.toFixed(0)}% of single flips give p > 0.05`,
        cls: "good",
      },
      {
        label: zh ? "TWSE OpenAPI 直接勾稽誤差" : "Direct TWSE OpenAPI Max Diff",
        value: `${k.reconciliation.twse_openapi_max_abs_diff_pct.toFixed(2)}%`,
        sub: zh
          ? `${k.reconciliation.twse_openapi_checked_firms} 家上市 + ${k.reconciliation.mops_vs_ifrs_matched_quarters} 季報 ${k.reconciliation.mops_vs_ifrs_within_1pct_share.toFixed(1)}% 吻合`
          : `${k.reconciliation.twse_openapi_checked_firms} TWSE firms exact · ${k.reconciliation.mops_vs_ifrs_within_1pct_share.toFixed(1)}% Q-rev within 1%`,
        cls: "good",
      },
    ];
    document.getElementById("kpi-strip").innerHTML = cards
      .map((c) => `<div class="kpi ${c.cls}"><span class="label">${esc(c.label)}</span><span class="value">${esc(c.value)}</span><span class="sub">${esc(c.sub)}</span></div>`)
      .join("");

    document.getElementById("recon-note").textContent = zh
      ? `資料稽核：${k.universe.total_companies} 家企業（${k.universe.twse_companies} 上市 + ${k.universe.tpex_companies} 上櫃，剔除 ${k.universe.excluded_pure_ip_companies.length} 家純 IP/委測無實體存貨公司 ${k.universe.excluded_pure_ip_companies.join("、")} 不計入 DIO），共 ${k.universe.company_quarter_obs.toLocaleString()} 筆季報（${k.universe.quarters_range}）與 ${k.universe.monthly_rev_obs.toLocaleString()} 筆月營收。`
      : `Audit scope: ${k.universe.total_companies} firms (${k.universe.twse_companies} TWSE + ${k.universe.tpex_companies} TPEx; ${k.universe.excluded_pure_ip_companies.length} pure IP / consignment-test firms ${k.universe.excluded_pure_ip_companies.join(", ")} excluded from DIO), ${k.universe.company_quarter_obs.toLocaleString()} quarterly IFRS filings (${k.universe.quarters_range}) and ${k.universe.monthly_rev_obs.toLocaleString()} monthly revenue records.`;
  }

  function renderTakeaways() {
    const k = state.data.kpis;
    const zh = state.lang === "zh";
    const t1 = state.data.tiers.find((t) => t.tier === "T1_IC_Design");
    const t2 = state.data.tiers.find((t) => t.tier === "T2_Foundry_Memory");
    const t5 = state.data.tiers.find((t) => t.tier === "T5_ODM_EMS_IPC");

    document.getElementById("takeaway-bw").textContent = zh
      ? `${k.universe.physical_inventory_companies} 家實體庫存企業中有 ${k.bullwhip.firms_with_bullwhip_gt_1} 家（${k.bullwhip.share_firms_bw_gt_1_pct}%）呈現長鞭放大（係數 > 1.0）。但各層長鞭係數差異不具統計顯著性（Kruskal-Wallis p = ${k.tier_significance.bullwhip_ratio.kruskal_wallis_p.toFixed(2)}），且並非單調遞增（IC 設計 ${t1.median_bullwhip_ratio.toFixed(2)}、系統代工 ${t5.median_bullwhip_ratio.toFixed(2)}）。真正穩健的層級差異是 2022–23 庫存去化期的 DIO 擺幅：IC 設計 +${t1.median_dio_swing_days.toFixed(1)} 天，逐層遞減至系統代工 +${t5.median_dio_swing_days.toFixed(1)} 天（Spearman p = ${k.tier_significance.dio_swing_days.spearman_p.toFixed(4)}）。`
      : `${k.bullwhip.firms_with_bullwhip_gt_1} of ${k.universe.physical_inventory_companies} physical-inventory firms (${k.bullwhip.share_firms_bw_gt_1_pct}%) amplify demand volatility (ratio > 1.0), but the tier differences in bullwhip ratio are not statistically significant (Kruskal-Wallis p = ${k.tier_significance.bullwhip_ratio.kruskal_wallis_p.toFixed(2)}) and not monotonic (IC Design ${t1.median_bullwhip_ratio.toFixed(2)}, ODM/EMS ${t5.median_bullwhip_ratio.toFixed(2)}). The robust tier pattern is the 2022–23 DIO swing: +${t1.median_dio_swing_days.toFixed(1)} days for IC Design, falling tier by tier to +${t5.median_dio_swing_days.toFixed(1)} days for ODM/EMS (Spearman p = ${k.tier_significance.dio_swing_days.spearman_p.toFixed(4)}).`;

    document.getElementById("takeaway-ccc").textContent = zh
      ? `各層 CCC 差異顯著（Kruskal-Wallis p = ${k.tier_significance.latest_ccc_days.kruskal_wallis_p.toFixed(3)}；${k.universe.latest_quarter}）：晶圓代工與記憶體扛下最長的 ${t2.latest_median_ccc_days.toFixed(1)} 天現金轉換週期（各分項中位數：DIO ${t2.latest_median_dio_days.toFixed(1)} 天、DPO ${t2.latest_median_dpo_days.toFixed(1)} 天），而系統代工在 ${t5.latest_median_gm_pct.toFixed(1)}% 毛利率下將 CCC 壓低至 ${t5.latest_median_ccc_days.toFixed(1)} 天（DIO ${t5.latest_median_dio_days.toFixed(1)} 天、DPO ${t5.latest_median_dpo_days.toFixed(1)} 天）。`
      : `Working-capital burden differs across tiers (Kruskal-Wallis p = ${k.tier_significance.latest_ccc_days.kruskal_wallis_p.toFixed(3)}; ${k.universe.latest_quarter}): Foundry & Memory absorb a ${t2.latest_median_ccc_days.toFixed(1)}-day median CCC (component medians: ${t2.latest_median_dio_days.toFixed(1)}d DIO, ${t2.latest_median_dpo_days.toFixed(1)}d DPO), while ODM/EMS firms survive on ${t5.latest_median_gm_pct.toFixed(1)}% gross margins with a ${t5.latest_median_ccc_days.toFixed(1)}-day CCC (${t5.latest_median_dio_days.toFixed(1)}d DIO, ${t5.latest_median_dpo_days.toFixed(1)}d DPO).`;

    document.getElementById("takeaway-ew").textContent = zh
      ? `誠實結論：單靠月營收的季報前樣本外 AUC 僅 ${k.early_warning_oos.prefiling_dio_auc.toFixed(3)}–${k.early_warning_oos.prefiling_gm_auc.toFixed(3)}，四項任務的 95% 信賴區間皆涵蓋 0.5（與隨機無法區分），部分原因是景氣上行期企業也會主動備貨拉高 DIO。DIO 跳升任務的前四分位警報準確率為 ${k.early_warning_oos.prefiling_dio_precision_pct.toFixed(1)}%（命中 ${k.early_warning_oos.prefiling_dio_alert_hits}，倍率 ${k.early_warning_oos.prefiling_dio_lift.toFixed(2)}×，95% 下限 ${k.early_warning_oos.prefiling_dio_lift_ci95_low.toFixed(2)}×），可作為季報前 35–65 天的初步篩選，而非獨立預測工具。`
      : `Honest finding: monthly revenue alone yields pre-filing out-of-sample AUC of only ${k.early_warning_oos.prefiling_dio_auc.toFixed(3)}–${k.early_warning_oos.prefiling_gm_auc.toFixed(3)}, and all four tasks have 95% CIs that include 0.5 (not distinguishable from chance), partly because intentional restocking raises DIO during booms too. For DIO jumps, top-quartile model alerts were right ${k.early_warning_oos.prefiling_dio_precision_pct.toFixed(1)}% of the time (${k.early_warning_oos.prefiling_dio_alert_hits} hits, ${k.early_warning_oos.prefiling_dio_lift.toFixed(2)}× lift, 95% lower bound ${k.early_warning_oos.prefiling_dio_lift_ci95_low.toFixed(2)}×): useful as a triage screen 35–65 days before IFRS filings, not as a stand-alone forecast.`;

    document.getElementById("takeaway-ai").textContent = zh
      ? `2023 均值至 2026 YTD，AI 受惠組（${k.ai_divergence.ai_firms_n} 家）營收中位數成長 +${k.ai_divergence.ai_median_rev_growth_23_to_26_pct.toFixed(1)}%，高於成熟/一般組（${k.ai_divergence.mature_firms_n} 家）的 +${k.ai_divergence.mature_median_rev_growth_23_to_26_pct.toFixed(1)}%（Mann-Whitney p = ${k.ai_divergence.rev_growth_mannwhitney_p.toFixed(3)}）。但 AI 分組是在 2026 年事後標註，單一公司改標即有 ${k.ai_divergence.single_label_flip_share_p_above_005_pct.toFixed(0)}% 情況使 p > 0.05，宜視為描述性結果；2026 DIO 差異（${k.ai_divergence.ai_median_dio_2026.toFixed(1)} 天 vs ${k.ai_divergence.mature_median_dio_2026.toFixed(1)} 天，p = ${k.ai_divergence.dio_2026_mannwhitney_p.toFixed(3)}）不顯著。`
      : `From 2023 average to 2026 YTD, firms labelled AI-levered (n=${k.ai_divergence.ai_firms_n}) grew quarterly revenue by a median +${k.ai_divergence.ai_median_rev_growth_23_to_26_pct.toFixed(1)}% vs. +${k.ai_divergence.mature_median_rev_growth_23_to_26_pct.toFixed(1)}% for broad/mature peers (n=${k.ai_divergence.mature_firms_n}, Mann-Whitney p = ${k.ai_divergence.rev_growth_mannwhitney_p.toFixed(3)}). The labels were assigned in 2026 with the outcome visible, and ${k.ai_divergence.single_label_flip_share_p_above_005_pct.toFixed(0)}% of single-firm label flips push p above 0.05, so treat this as descriptive. The 2026 DIO gap (${k.ai_divergence.ai_median_dio_2026.toFixed(1)}d vs. ${k.ai_divergence.mature_median_dio_2026.toFixed(1)}d, p = ${k.ai_divergence.dio_2026_mannwhitney_p.toFixed(3)}) is not significant.`;
  }

  function svgHBar(elId, items, valFmt, opts = {}) {
    const W = opts.width || 600;
    const rowH = opts.rowH || 36;
    const pad = { t: 12, r: opts.padR || 124, b: 14, l: opts.padL || 176 };
    const H = pad.t + pad.b + items.length * rowH;
    const iw = W - pad.l - pad.r;
    const minV = Math.min(0, ...items.map((d) => d.value));
    const maxV = Math.max(...items.map((d) => d.value), opts.refLine || 1);
    const hasNeg = minV < 0;
    const negPad = hasNeg ? Math.max(Math.abs(minV) * 1.4, maxV * 0.08) : 0;
    const domainMin = hasNeg ? -negPad : 0;
    const span = Math.max(maxV - domainMin, 1e-6);
    const xPos = (v) => pad.l + ((v - domainMin) / span) * iw;
    const x0 = xPos(0);

    let body = `<line x1="${x0.toFixed(1)}" y1="${pad.t}" x2="${x0.toFixed(1)}" y2="${H - pad.b}" stroke="${cssVar("--muted")}" stroke-width="1"/>`;
    if (opts.refLine != null) {
      const rx = xPos(opts.refLine);
      body += `<line x1="${rx.toFixed(1)}" y1="${pad.t}" x2="${rx.toFixed(1)}" y2="${H - pad.b}" stroke="${cssVar("--red")}" stroke-dasharray="4,3" stroke-width="1.4"/>`;
    }
    items.forEach((d, i) => {
      const y = pad.t + i * rowH;
      const xv = xPos(d.value);
      const bx = Math.min(x0, xv), bw = Math.max(Math.abs(xv - x0), 2);
      const lbl = d.label.length > 24 ? d.label.slice(0, 23) + "…" : d.label;
      body += `<text x="${pad.l - 10}" y="${y + 20}" text-anchor="end" font-size="11.2" fill="${cssVar("--ink")}">${esc(lbl)}</text>`;
      body += `<rect x="${bx.toFixed(1)}" y="${y + 6}" width="${bw.toFixed(1)}" height="20" rx="4" fill="${d.color}"/>`;
      // Place negative labels to the right of x0 + 6 so they NEVER overlap the y-axis label column!
      const tx = d.value >= 0 ? bx + bw + 6 : x0 + 6;
      body += `<text x="${tx.toFixed(1)}" y="${y + 20}" text-anchor="start" font-size="11" font-weight="700" fill="${d.value < 0 ? cssVar("--red") : cssVar("--ink")}">${esc(valFmt(d))}</text>`;
    });
    document.getElementById(elId).innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(opts.aria || elId)}">${body}</svg>`;
  }

  function renderBullwhip() {
    const tiers = state.data.tiers;
    const aggWord = state.lang === "zh" ? "整體" : "agg";
    svgHBar(
      "chart-bullwhip",
      tiers.map((t) => ({
        label: tierLabel(t.tier),
        value: t.median_bullwhip_ratio,
        agg: t.tier_aggregate_bullwhip,
        color: tierColor(t.tier),
      })),
      (d) => `${d.value.toFixed(2)} (${aggWord} ${d.agg.toFixed(2)})`,
      { refLine: 1.0, padL: 158, padR: 132, aria: "Bullwhip ratio by supply chain tier" }
    );
    svgHBar(
      "chart-dio-swing",
      tiers.map((t) => ({
        label: tierLabel(t.tier),
        value: t.median_dio_swing_days,
        color: tierColor(t.tier),
      })),
      (d) => `${d.value >= 0 ? "+" : ""}${d.value.toFixed(1)}d`,
      { padL: 158, padR: 72, aria: "2022-2023 DIO swing by tier" }
    );
  }

  function renderCcc() {
    document.querySelectorAll("[data-reg]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-reg") === state.regime));
    });
    const rows = state.data.regime_ccc.filter((r) => r.regime === state.regime);
    const navy = cssVar("--accent"), dsoCol = cssVar("--dso"), teal = cssVar("--teal"), red = cssVar("--red"), muted = cssVar("--muted"), surf = cssVar("--surface");
    const zh = state.lang === "zh";
    document.getElementById("ccc-chart-title").textContent =
      (zh ? "各層級營運資金天數結構 — " : "Tier Working Capital Breakdown — ") + regimeLabel(state.regime);

    const W = 560, H = 260, pad = { t: 26, r: 16, b: 40, l: 46 };
    const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
    const yMin = -90, yMax = 195;
    const yPos = (v) => pad.t + ih - ((v - yMin) / (yMax - yMin)) * ih;
    let grid = "";
    for (let v = -50; v <= 150; v += 50) {
      grid += `<line x1="${pad.l}" y1="${yPos(v)}" x2="${W - pad.r}" y2="${yPos(v)}" stroke="${v === 0 ? muted : cssVar("--line")}" stroke-width="${v === 0 ? 1.3 : 1}"/>`;
      grid += `<text x="${pad.l - 6}" y="${yPos(v) + 4}" text-anchor="end" font-size="10.5" fill="${cssVar("--soft")}">${v}d</text>`;
    }
    const slot = iw / Math.max(rows.length, 1), bw = 38;
    let bars = "", cccPts = "", markers = "";
    rows.forEach((r, i) => {
      const cx = pad.l + (i + 0.5) * slot;
      const y0 = yPos(0), yDio = yPos(r.median_dio), yTop = yPos(r.median_dio + r.median_dso), yDpo = yPos(-r.median_dpo);
      bars += `<rect x="${(cx - bw / 2).toFixed(1)}" y="${yDio.toFixed(1)}" width="${bw}" height="${Math.max(y0 - yDio, 0).toFixed(1)}" fill="${navy}"/>`;
      bars += `<rect x="${(cx - bw / 2).toFixed(1)}" y="${yTop.toFixed(1)}" width="${bw}" height="${Math.max(yDio - yTop, 0).toFixed(1)}" fill="${dsoCol}"/>`;
      bars += `<rect x="${(cx - bw / 2).toFixed(1)}" y="${y0.toFixed(1)}" width="${bw}" height="${Math.max(yDpo - y0, 0).toFixed(1)}" fill="${teal}"/>`;
      bars += `<text x="${cx.toFixed(1)}" y="${H - 12}" text-anchor="middle" font-size="10.5" fill="${cssVar("--ink")}">${esc(r.tier.split("_")[0])}</text>`;
      const yc = yPos(r.median_ccc);
      cccPts += (cccPts ? " L" : "M") + `${cx.toFixed(1)},${yc.toFixed(1)}`;
      // High-contrast surface pill behind CCC label so it ALWAYS passes WCAG AA/AAA in Light & Dark modes!
      const pillY = Math.max(pad.t + 2, yc - 24);
      markers += `<circle cx="${cx.toFixed(1)}" cy="${yc.toFixed(1)}" r="4.5" fill="${red}" stroke="${surf}" stroke-width="1.5"/>`;
      markers += `<rect x="${(cx - 21).toFixed(1)}" y="${pillY.toFixed(1)}" width="42" height="16" rx="4" fill="${surf}" stroke="${red}" stroke-width="1"/>`;
      markers += `<text x="${cx.toFixed(1)}" y="${(pillY + 12).toFixed(1)}" text-anchor="middle" font-size="10" font-weight="700" fill="${red}">${r.median_ccc.toFixed(0)}d</text>`;
    });
    const leg = `<g font-size="10.5" fill="${cssVar("--soft")}">
      <rect x="${pad.l}" y="6" width="10" height="10" fill="${navy}"/><text x="${pad.l + 14}" y="15">DIO</text>
      <rect x="${pad.l + 55}" y="6" width="10" height="10" fill="${dsoCol}"/><text x="${pad.l + 69}" y="15">DSO</text>
      <rect x="${pad.l + 115}" y="6" width="10" height="10" fill="${teal}"/><text x="${pad.l + 129}" y="15">−DPO</text>
      <circle cx="${pad.l + 185}" cy="11" r="4" fill="${red}"/><text x="${pad.l + 194}" y="15">${zh ? "淨 CCC" : "Net CCC"}</text>
    </g>`;
    document.getElementById("chart-ccc").innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Working capital CCC breakdown by tier">${grid}${bars}<path d="${cccPts}" fill="none" stroke="${red}" stroke-width="2.1"/>${markers}${leg}</svg>`;

    // Quarterly Median DIO lines across 5 tiers
    const tq = state.data.tier_quarterly;
    const qs = [...new Set(tq.map((r) => r.quarter))].sort();
    const W2 = 560, H2 = 260, p2 = { t: 18, r: 16, b: 32, l: 46 };
    const iw2 = W2 - p2.l - p2.r, ih2 = H2 - p2.t - p2.b;
    const maxDio = Math.max(...tq.map((r) => r.median_dio || 0), 150);
    const yMax2 = Math.ceil(maxDio / 20) * 20 + 10;
    const xQ = (i) => p2.l + (i / Math.max(qs.length - 1, 1)) * iw2;
    const yD = (v) => p2.t + ih2 - ((v - 20) / (yMax2 - 20)) * ih2;
    let g2 = "";
    for (let v = 40; v <= yMax2; v += 40) {
      g2 += `<line x1="${p2.l}" y1="${yD(v)}" x2="${W2 - p2.r}" y2="${yD(v)}" stroke="${cssVar("--line")}"/>`;
      g2 += `<text x="${p2.l - 6}" y="${yD(v) + 4}" text-anchor="end" font-size="10.5" fill="${cssVar("--soft")}">${v}d</text>`;
    }
    qs.forEach((q, i) => {
      if (q.endsWith("Q1")) g2 += `<text x="${xQ(i)}" y="${H2 - 10}" text-anchor="middle" font-size="10.5" fill="${cssVar("--soft")}">${q.slice(0, 4)}</text>`;
    });
    const tierIds = state.data.tiers.map((t) => t.tier);
    let lines = "";
    tierIds.forEach((tid) => {
      const m = new Map(tq.filter((r) => r.tier === tid).map((r) => [r.quarter, r.median_dio]));
      let d = "";
      qs.forEach((q, i) => {
        if (m.has(q)) d += (d ? " L" : "M") + `${xQ(i).toFixed(1)},${yD(m.get(q)).toFixed(1)}`;
      });
      lines += `<path d="${d}" fill="none" stroke="${tierColor(tid)}" stroke-width="2.1"/>`;
    });
    document.getElementById("chart-dio-traj").innerHTML = `<svg viewBox="0 0 ${W2} ${H2}" role="img" aria-label="Quarterly median DIO trajectory across 5 tiers">${g2}${lines}</svg>`;
    document.getElementById("legend-dio-traj").innerHTML = tierIds
      .map((tid) => `<span><i class="swatch" style="background:${tierColor(tid)}"></i>${esc(tierLabel(tid))}</span>`)
      .join("");
  }

  function renderEarlyWarning() {
    const bkt = state.data.signal_buckets;
    const zh = state.lang === "zh";
    const red = cssVar("--red"), amber = cssVar("--amber");
    const W = 560, H = 245, pad = { t: 26, r: 16, b: 42, l: 44 };
    const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
    const yMax = Math.max(...bkt.map((r) => Math.max(r.dio_jump_10d_rate_pct, r.gm_drop_2pp_rate_pct)), 40) * 1.22;
    const yPos = (v) => pad.t + ih - (v / yMax) * ih;
    let grid = "";
    for (let g = 0; g <= 4; g++) {
      const v = (g / 4) * yMax;
      grid += `<line x1="${pad.l}" y1="${yPos(v)}" x2="${W - pad.r}" y2="${yPos(v)}" stroke="${cssVar("--line")}"/>`;
      grid += `<text x="${pad.l - 6}" y="${yPos(v) + 4}" text-anchor="end" font-size="10.5" fill="${cssVar("--soft")}">${v.toFixed(0)}%</text>`;
    }
    const shortLbl = ["<−15%", "−15..0%", "0..+20%", ">+20%"];
    const slot = iw / bkt.length, bw = 28;
    let bars = "";
    bkt.forEach((r, i) => {
      const cx = pad.l + (i + 0.5) * slot;
      const y1 = yPos(r.dio_jump_10d_rate_pct), y2 = yPos(r.gm_drop_2pp_rate_pct);
      bars += `<rect x="${cx - bw - 2}" y="${y1}" width="${bw}" height="${yPos(0) - y1}" rx="3" fill="${red}"/>`;
      bars += `<text x="${cx - bw / 2 - 2}" y="${y1 - 4}" text-anchor="middle" font-size="10" font-weight="700" fill="${cssVar("--ink")}">${r.dio_jump_10d_rate_pct.toFixed(0)}%</text>`;
      bars += `<rect x="${cx + 2}" y="${y2}" width="${bw}" height="${yPos(0) - y2}" rx="3" fill="${amber}"/>`;
      bars += `<text x="${cx + bw / 2 + 2}" y="${y2 - 4}" text-anchor="middle" font-size="10" font-weight="700" fill="${cssVar("--ink")}">${r.gm_drop_2pp_rate_pct.toFixed(0)}%</text>`;
      bars += `<text x="${cx}" y="${H - 14}" text-anchor="middle" font-size="11" fill="${cssVar("--ink")}">${shortLbl[i]}</text>`;
    });
    const leg = `<g font-size="10.5" fill="${cssVar("--soft")}">
      <rect x="${pad.l}" y="6" width="10" height="10" fill="${red}"/><text x="${pad.l + 14}" y="15">${zh ? "DIO 跳升 ≥ +10天" : "DIO Jump ≥ +10d"}</text>
      <rect x="${pad.l + 150}" y="6" width="10" height="10" fill="${amber}"/><text x="${pad.l + 164}" y="15">${zh ? "毛利率下滑 ≤ −2pp" : "GM Drop ≤ −2pp"}</text>
    </g>`;
    document.getElementById("chart-ew-buckets").innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Monthly revenue YoY buckets vs quarterly DIO jump and GM drop incidence">${grid}${bars}${leg}</svg>`;

    const ew = state.data.early_warning;
    const hdr = zh
      ? ["樣本外任務", `基準率 (n=${ew[0].test_n})`, "AUC [95% CI]", "準確率 (命中/警報)", "倍率 (95% 下限)", "簡易規則 (倍率)"]
      : ["Task (OOS 2024–26)", `Base (n=${ew[0].test_n})`, "AUC [95% CI]", "Model (hits/alerts)", "Lift (95% low)", "Simple Rule (lift)"];
    document.getElementById("table-ew").innerHTML = `
      <table class="compact">
        <thead><tr>
          <th class="left">${hdr[0]}</th><th>${hdr[1]}</th><th>${hdr[2]}</th><th>${hdr[3]}</th><th>${hdr[4]}</th><th>${hdr[5]}</th>
        </tr></thead>
        <tbody>${ew.map((r) => `<tr>
          <td class="left"><strong>${esc(zh ? (TASK_ZH[r.task] || r.task) : r.task.replace(/_/g, " "))}</strong></td>
          <td>${r.test_base_rate_pct.toFixed(1)}%</td><td>${r.test_roc_auc.toFixed(3)}<br><span class="ci">[${r.test_auc_ci95_low.toFixed(2)}–${r.test_auc_ci95_high.toFixed(2)}]</span></td>
          <td>${r.model_alert_precision_pct.toFixed(1)}%<br><span class="ci">${r.model_alert_hits_n}/${r.model_alerts_n}</span></td><td><strong>${r.model_precision_lift.toFixed(2)}×</strong><br><span class="ci">≥${r.model_lift_ci95_low.toFixed(2)}×</span></td>
          <td>${r.simple_rule_precision_pct.toFixed(1)}%<br><span class="ci">${r.simple_rule_lift.toFixed(2)}× (≥${r.simple_rule_lift_ci95_low.toFixed(2)}×)</span></td>
        </tr>`).join("")}</tbody>
      </table>`;
  }

  function renderAi() {
    const af = state.data.ai_firms;
    const zh = state.lang === "zh";
    const navy = cssVar("--accent"), amber = cssVar("--amber");
    const pick = [...af.slice(0, 8), ...af.slice(-4)];
    svgHBar(
      "chart-ai-rev",
      pick.map((r) => ({
        label: `${r.stock_id} ${zh ? (r.name_zh || r.name_en) : r.name_en}`,
        value: r.rev_growth_23_to_26_pct,
        color: r.ai_exposure === "AI_Levered" ? navy : amber,
      })),
      (d) => `${d.value >= 0 ? "+" : ""}${d.value.toFixed(0)}%`,
      { padL: 185, padR: 68, rowH: 30, aria: "Top and bottom companies by 2023 to 2026 revenue growth" }
    );

    const traj = state.data.ai_trajectory;
    const qs = [...new Set(traj.map((r) => r.quarter))].sort();
    const W = 560, H = 265, p = { t: 18, r: 16, b: 32, l: 46 };
    const iw = W - p.l - p.r, ih = H - p.t - p.b;
    const yMin = 35;
    const yMax = Math.ceil(Math.max(...traj.map((r) => r.median_dio_days || 0), 118) / 10) * 10 + 5;
    const xQ = (i) => p.l + (i / Math.max(qs.length - 1, 1)) * iw;
    const yD = (v) => p.t + ih - ((v - yMin) / (yMax - yMin)) * ih;
    let g = "";
    for (let v = 40; v <= yMax; v += 20) {
      g += `<line x1="${p.l}" y1="${yD(v)}" x2="${W - p.r}" y2="${yD(v)}" stroke="${cssVar("--line")}"/>`;
      g += `<text x="${p.l - 6}" y="${yD(v) + 4}" text-anchor="end" font-size="10.5" fill="${cssVar("--soft")}">${v}d</text>`;
    }
    qs.forEach((q, i) => {
      if (q.endsWith("Q1")) g += `<text x="${xQ(i)}" y="${H - 10}" text-anchor="middle" font-size="10.5" fill="${cssVar("--soft")}">${q.slice(0, 4)}</text>`;
    });
    let lines = "";
    [["AI_Levered", navy], ["Broad_Mature", amber]].forEach(([grp, col]) => {
      const m = new Map(traj.filter((r) => r.ai_exposure === grp).map((r) => [r.quarter, r.median_dio_days]));
      let d = "";
      qs.forEach((q, i) => {
        if (m.has(q)) d += (d ? " L" : "M") + `${xQ(i).toFixed(1)},${yD(m.get(q)).toFixed(1)}`;
      });
      lines += `<path d="${d}" fill="none" stroke="${col}" stroke-width="2.5"/>`;
    });
    const ai = state.data.kpis.ai_divergence;
    document.getElementById("chart-ai-dio").innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Median DIO trajectory AI-levered vs broad mature firms">${g}${lines}</svg>`;
    document.getElementById("legend-ai-dio").innerHTML =
      `<span><i class="swatch" style="background:${navy}"></i>${zh ? `AI 受惠組 (n=${ai.ai_firms_n})` : `AI-Levered (n=${ai.ai_firms_n})`}</span>
       <span><i class="swatch" style="background:${amber}"></i>${zh ? `成熟/一般組 (n=${ai.mature_firms_n})` : `Broad / Mature (n=${ai.mature_firms_n})`}</span>`;
  }

  function renderFirms() {
    const zh = state.lang === "zh";
    const k = state.data.kpis;
    let rows = state.data.firms;
    if (state.tierFilter !== "ALL") rows = rows.filter((r) => r.tier === state.tierFilter);
    if (state.aiFilter !== "ALL") rows = rows.filter((r) => r.ai_exposure === state.aiFilter);
    if (state.search) {
      const q = state.search.toLowerCase();
      rows = rows.filter((r) =>
        String(r.stock_id ?? "").toLowerCase().includes(q) ||
        String(r.name_en ?? "").toLowerCase().includes(q) ||
        String(r.name_zh ?? "").toLowerCase().includes(q)
      );
    }
    document.getElementById("firm-count-note").textContent = zh
      ? `顯示 ${rows.length} / ${k.universe.total_companies} 家企業`
      : `Showing ${rows.length} of ${k.universe.total_companies} companies`;

    const fmtN = (v, dec, suffix = "", signed = false) => {
      if (v == null || Number.isNaN(Number(v))) return "N/A*";
      const n = Number(v);
      const sign = signed && n > 0 ? "+" : "";
      return `${sign}${n.toFixed(dec)}${suffix}`;
    };

    const hdr = zh
      ? ["代號", "公司名稱", "層級", "組別", "長鞭係數", "22–23 波動", "DIO", "DSO", "DPO", "CCC", "毛利率", `${k.universe.latest_quarter} 營收 (億)`]
      : ["ID", "Company", "Tier", "Group", "Bullwhip", "22–23 Swing", "DIO", "DSO", "DPO", "CCC", "GM %", `${k.universe.latest_quarter} Rev (NT$B)`];

    const tbody = rows.length
      ? rows.map((r) => `<tr>
          <td class="left"><strong>${esc(r.stock_id)}</strong></td>
          <td class="left">${esc(zh ? `${r.name_zh} (${r.name_en})` : `${r.name_en} (${r.name_zh})`)}</td>
          <td class="left">${esc(tierLabel(r.tier))}</td>
          <td><span class="badge ${r.ai_exposure === "AI_Levered" ? "ai" : "mat"}">${r.ai_exposure === "AI_Levered" ? "AI" : (zh ? "成熟" : "Mature")}</span></td>
          <td>${r.bullwhip_ratio != null ? `<span class="badge ${r.bullwhip_ratio > 1.5 ? "crit" : "ok"}">${Number(r.bullwhip_ratio).toFixed(2)}</span>` : "N/A*"}</td>
          <td>${fmtN(r.dio_swing_days, 1, "d", true)}</td>
          <td>${fmtN(r.latest_dio_days, 1)}</td><td>${fmtN(r.latest_dso_days, 1)}</td>
          <td>${fmtN(r.latest_dpo_days, 1)}</td><td><strong>${fmtN(r.latest_ccc_days, 1)}</strong></td>
          <td>${fmtN(r.latest_gm_pct, 1, "%")}</td><td>${zh ? fmtN(r.latest_rev_bn_ntd != null ? Number(r.latest_rev_bn_ntd) * 10 : null, 1, "億") : fmtN(r.latest_rev_bn_ntd, 1, "B")}</td>
        </tr>`).join("")
      : `<tr class="empty-row"><td colspan="12">${zh ? "查無符合篩選條件的企業。" : "No matching companies for current filters."}</td></tr>`;

    document.getElementById("table-firms").innerHTML = `
      <table>
        <thead><tr>
          <th class="left">${hdr[0]}</th><th class="left">${hdr[1]}</th><th class="left">${hdr[2]}</th><th>${hdr[3]}</th>
          <th>${hdr[4]}</th><th>${hdr[5]}</th><th>${hdr[6]}</th><th>${hdr[7]}</th><th>${hdr[8]}</th><th>${hdr[9]}</th><th>${hdr[10]}</th><th>${hdr[11]}</th>
        </tr></thead>
        <tbody>${tbody}</tbody>
      </table>`;

    document.getElementById("firm-footnote").textContent = zh
      ? `* 註：${k.universe.excluded_pure_ip_companies.join("、")}（力旺純 IP 授權、欣銓純晶圓委測）無自有實體產品存貨與一般應付帳款，故 DIO / DPO / CCC 與長鞭係數標示為 N/A* 且不納入層級存貨中位數。`
      : `* Note: ${k.universe.excluded_pure_ip_companies.join(", ")} (eMemory pure IP licensing; Ardentec consignment wafer testing) hold no physical product inventory or standard trade payables; DIO, DPO, CCC, and bullwhip are marked N/A* and excluded from tier inventory medians.`;
  }

  function renderAll() {
    applyI18n();
    renderKpis();
    renderTakeaways();
    renderBullwhip();
    renderCcc();
    renderEarlyWarning();
    renderAi();
    renderFirms();
  }

  function bindEvents() {
    document.getElementById("btn-en").addEventListener("click", () => { state.lang = "en"; renderAll(); });
    document.getElementById("btn-zh").addEventListener("click", () => { state.lang = "zh"; renderAll(); });
    document.getElementById("btn-theme").addEventListener("click", () => {
      state.theme = state.theme === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", state.theme);
      renderAll();
    });
    document.querySelectorAll("[data-reg]").forEach((b) => {
      b.addEventListener("click", () => { state.regime = b.getAttribute("data-reg"); renderCcc(); });
    });
    document.getElementById("filter-tier").addEventListener("change", (e) => { state.tierFilter = e.target.value; renderFirms(); });
    document.getElementById("filter-ai").addEventListener("change", (e) => { state.aiFilter = e.target.value; renderFirms(); });
    document.getElementById("filter-search").addEventListener("input", (e) => { state.search = e.target.value.trim(); renderFirms(); });
  }

  fetch("data.json")
    .then((r) => r.json())
    .then((data) => {
      state.data = data;
      bindEvents();
      renderAll();
    })
    .catch((err) => {
      document.getElementById("kpi-strip").innerHTML = `<div class="kpi alert"><span class="label">Load error</span><span class="sub">${esc(err)}</span></div>`;
    });
})();
