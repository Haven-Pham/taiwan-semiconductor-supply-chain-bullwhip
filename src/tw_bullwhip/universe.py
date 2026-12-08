"""Curated 35-company, 5-tier Taiwan semiconductor & electronics supply chain universe (TWSE/TPEx)."""
from __future__ import annotations

import pandas as pd

TIER_ORDER = [
    "T1_IC_Design",
    "T2_Foundry_Memory",
    "T3_OSAT_Equip",
    "T4_PCB_Components",
    "T5_ODM_EMS_IPC",
]

TIER_LABELS = {
    "T1_IC_Design": ("Tier 1: IC Design", "第一層：IC 設計"),
    "T2_Foundry_Memory": ("Tier 2: Foundry & Memory", "第二層：晶圓代工與記憶體"),
    "T3_OSAT_Equip": ("Tier 3: OSAT & Equip/Tools", "第三層：封測與設備耗材"),
    "T4_PCB_Components": ("Tier 4: PCB & Components", "第四層：載板、PCB與零組件"),
    "T5_ODM_EMS_IPC": ("Tier 5: ODM / EMS / IPC", "第五層：系統代工與工業電腦"),
}

# (stock_id, name_en, name_zh, tier, market, ai_exposure)
# ai_exposure: 'AI_Levered' vs 'Broad_Mature' structural classification for the Q5 divergence test.
# NOTE: labels were assigned when the project was built (2026), with 2024-2026 results already public,
# so they are an ex-post classification, not a pre-registered one. compute_ai_divergence reports
# leave-one-out and single-label-flip robustness checks for this reason.
UNIVERSE_ROWS = [
    # Tier 1 — IC Design (7)
    ("2454", "MediaTek", "聯發科", "T1_IC_Design", "TWSE", "AI_Levered"),
    ("3034", "Novatek", "聯詠", "T1_IC_Design", "TWSE", "Broad_Mature"),
    ("2379", "Realtek", "瑞昱", "T1_IC_Design", "TWSE", "Broad_Mature"),
    ("3661", "Alchip", "世芯-KY", "T1_IC_Design", "TWSE", "AI_Levered"),
    ("5274", "ASPEED", "信驊", "T1_IC_Design", "TPEx", "AI_Levered"),
    ("3529", "eMemory", "力旺", "T1_IC_Design", "TPEx", "AI_Levered"),
    ("3035", "Faraday", "智原", "T1_IC_Design", "TWSE", "Broad_Mature"),
    # Tier 2 — Wafer Foundry & Memory Fab (7)
    ("2330", "TSMC", "台積電", "T2_Foundry_Memory", "TWSE", "AI_Levered"),
    ("2303", "UMC", "聯電", "T2_Foundry_Memory", "TWSE", "Broad_Mature"),
    ("5347", "VIS (Vanguard)", "世界先進", "T2_Foundry_Memory", "TPEx", "Broad_Mature"),
    ("6488", "GlobalWafers", "環球晶", "T2_Foundry_Memory", "TPEx", "Broad_Mature"),
    ("2408", "Nanya Tech", "南亞科", "T2_Foundry_Memory", "TWSE", "Broad_Mature"),
    ("2344", "Winbond", "華邦電", "T2_Foundry_Memory", "TWSE", "Broad_Mature"),
    ("2337", "Macronix", "旺宏", "T2_Foundry_Memory", "TWSE", "Broad_Mature"),
    # Tier 3 — OSAT, Testing & Semiconductor Equip/Tools (7)
    ("3711", "ASE Technology", "日月光投控", "T3_OSAT_Equip", "TWSE", "AI_Levered"),
    ("2449", "KYEC", "京元電子", "T3_OSAT_Equip", "TWSE", "AI_Levered"),
    ("6239", "Powertech (PTI)", "力成", "T3_OSAT_Equip", "TWSE", "Broad_Mature"),
    ("3264", "Ardentec", "欣銓", "T3_OSAT_Equip", "TPEx", "Broad_Mature"),
    ("8150", "ChipMOS", "南茂", "T3_OSAT_Equip", "TWSE", "Broad_Mature"),
    ("8021", "Topoint", "尖點科技", "T3_OSAT_Equip", "TWSE", "Broad_Mature"),
    ("6196", "Marketech (MIC)", "帆宣", "T3_OSAT_Equip", "TWSE", "AI_Levered"),
    # Tier 4 — PCB, Substrates & Power/Passive Components (7)
    ("3037", "Unimicron", "欣興", "T4_PCB_Components", "TWSE", "AI_Levered"),
    ("8046", "Nan Ya PCB", "南電", "T4_PCB_Components", "TWSE", "Broad_Mature"),
    ("3189", "Kinsus", "景碩", "T4_PCB_Components", "TWSE", "Broad_Mature"),
    ("2383", "Elite Material (EMC)", "台光電", "T4_PCB_Components", "TWSE", "AI_Levered"),
    ("2368", "Gold Circuit (GCE)", "金像電", "T4_PCB_Components", "TWSE", "AI_Levered"),
    ("2327", "Yageo", "國巨", "T4_PCB_Components", "TWSE", "Broad_Mature"),
    ("2308", "Delta Electronics", "台達電", "T4_PCB_Components", "TWSE", "AI_Levered"),
    # Tier 5 — ODM, EMS, AI Servers & Industrial Computers (7)
    ("2317", "Hon Hai (Foxconn)", "鴻海", "T5_ODM_EMS_IPC", "TWSE", "AI_Levered"),
    ("2382", "Quanta Computer", "廣達", "T5_ODM_EMS_IPC", "TWSE", "AI_Levered"),
    ("3231", "Wistron", "緯創", "T5_ODM_EMS_IPC", "TWSE", "AI_Levered"),
    ("6669", "Wiwynn", "緯穎", "T5_ODM_EMS_IPC", "TWSE", "AI_Levered"),
    ("2356", "Inventec", "英業達", "T5_ODM_EMS_IPC", "TWSE", "AI_Levered"),
    ("4938", "Pegatron", "和碩", "T5_ODM_EMS_IPC", "TWSE", "Broad_Mature"),
    ("2395", "Advantech", "研華", "T5_ODM_EMS_IPC", "TWSE", "Broad_Mature"),
]


def get_universe_df() -> pd.DataFrame:
    df = pd.DataFrame(
        UNIVERSE_ROWS,
        columns=["stock_id", "name_en", "name_zh", "tier", "market", "ai_exposure"],
    )
    df["tier_rank"] = df["tier"].map({t: i + 1 for i, t in enumerate(TIER_ORDER)})
    return df
