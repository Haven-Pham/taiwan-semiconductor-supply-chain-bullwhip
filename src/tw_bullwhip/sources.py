"""Download 100% real public Taiwan financial & macro data (FinMind/MOPS, TWSE OpenAPI, MOEA)."""
from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

from tw_bullwhip.universe import get_universe_df

USER_AGENT = "Mozilla/5.0 (taiwan-semiconductor-supply-chain-bullwhip)"

MOEA_SOURCES = {
    "export_orders_ict": "https://service.moea.gov.tw/EE520/opendata/經濟部統計處_外銷訂單_資訊通訊產品.csv",
    "export_orders_electronics": "https://service.moea.gov.tw/EE520/opendata/經濟部統計處_外銷訂單_電子產品.csv",
    "mfg_prod_index": "https://service.moea.gov.tw/EE520/opendata/經濟部統計處_製造業季節調整後生產量指數.csv",
    "mfg_inventory_ratio": "https://service.moea.gov.tw/EE520/opendata/經濟部統計處_製造業存貨率.csv",
}

TWSE_OPENAPI_SOURCES = {
    "twse_month_rev_latest": "https://openapi.twse.com.tw/v1/opendata/t187ap05_L",
    "twse_bs_latest": "https://openapi.twse.com.tw/v1/opendata/t187ap07_L_ci",
    "twse_is_latest": "https://openapi.twse.com.tw/v1/opendata/t187ap06_L_ci",
}

FINMIND_URL = "https://api.finmindtrade.com/api/v4/data"
BS_KEEP_TYPES = {
    "Inventories",
    "AccountsReceivableNet",
    "AccountsReceivableDuefromRelatedPartiesNet",
    "BillsReceivableNet",
    "AccountsPayable",
    "AccountsPayableToRelatedParties",
    "BillsPayable",
    "CashAndCashEquivalents",
    "TotalAssets",
    "CurrentAssets",
    "CurrentLiabilities",
    "Equity",
}
IS_KEEP_TYPES = {
    "Revenue",
    "CostOfGoodsSold",
    "GrossProfit",
    "OperatingIncome",
    "PreTaxIncome",
    "IncomeAfterTaxes",
}


def encode_url(url: str) -> str:
    parts = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit(
        (parts.scheme, parts.netloc, urllib.parse.quote(parts.path, safe="/%"), parts.query, parts.fragment)
    )


def _fetch_bytes(url: str, retries: int = 3, sleep_base: float = 2.0) -> bytes:
    req = urllib.request.Request(encode_url(url), headers={"User-Agent": USER_AGENT})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                return resp.read()
        except OSError:
            if attempt == retries - 1:
                raise
            time.sleep(sleep_base * (attempt + 1))
    raise RuntimeError("unreachable")


def _fetch_finmind(dataset: str, stock_id: str, start_date: str = "2018-01-01") -> list[dict]:
    qs = urllib.parse.urlencode({"dataset": dataset, "data_id": stock_id, "start_date": start_date})
    raw = _fetch_bytes(f"{FINMIND_URL}?{qs}")
    obj = json.loads(raw.decode("utf-8"))
    if obj.get("status") != 200:
        raise RuntimeError(f"FinMind {dataset}/{stock_id} returned status={obj.get('status')} msg={obj.get('msg')}")
    return obj.get("data", [])


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download_all(raw_dir: str | Path, start_date: str = "2018-01-01", pause_sec: float = 0.25) -> dict:
    """Download MOEA CSVs, TWSE OpenAPI verification snapshots, and 35-company FinMind/MOPS histories."""
    raw = Path(raw_dir)
    raw.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict] = {}

    # 1. MOEA official macro CSVs
    print("1/3 Downloading 4 official MOEA CSV datasets...")
    for name, url in MOEA_SOURCES.items():
        payload = _fetch_bytes(url)
        target = raw / f"moea_{name}.csv"
        target.write_bytes(payload)
        manifest[f"moea_{name}"] = {
            "source": "MOEA Department of Statistics",
            "url": url,
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "downloaded_utc": datetime.now(timezone.utc).isoformat(),
        }
        print(f"  moea_{name:<28} {len(payload):>10,} bytes")

    # 2. TWSE OpenAPI direct exchange verification snapshots
    print("2/3 Downloading 3 direct TWSE OpenAPI verification snapshots...")
    for name, url in TWSE_OPENAPI_SOURCES.items():
        payload = _fetch_bytes(url)
        target = raw / f"{name}.json"
        target.write_bytes(payload)
        manifest[name] = {
            "source": "TWSE OpenAPI",
            "url": url,
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "downloaded_utc": datetime.now(timezone.utc).isoformat(),
        }
        print(f"  {name:<33} {len(payload):>10,} bytes")

    # 3. FinMind (MOPS IFRS & monthly revenue) for all 35 companies
    universe = get_universe_df()
    print(f"3/3 Downloading MOPS monthly revenue, BS & IS for {len(universe)} companies (since {start_date})...")
    mr_rows: list[dict] = []
    bs_rows: list[dict] = []
    is_rows: list[dict] = []
    failures: dict[str, str] = {}

    for idx, row in enumerate(universe.itertuples(index=False), start=1):
        sid = row.stock_id
        try:
            mr = _fetch_finmind("TaiwanStockMonthRevenue", sid, start_date=start_date)
            mr_rows.extend(mr)
            time.sleep(pause_sec)

            bs = _fetch_finmind("TaiwanStockBalanceSheet", sid, start_date=start_date)
            bs_rows.extend([r for r in bs if r.get("type") in BS_KEEP_TYPES])
            time.sleep(pause_sec)

            is_ = _fetch_finmind("TaiwanStockFinancialStatements", sid, start_date=start_date)
            is_rows.extend([r for r in is_ if r.get("type") in IS_KEEP_TYPES])
            time.sleep(pause_sec)

            print(f"  [{idx:02d}/{len(universe)}] {sid} {row.name_en:<20} MR={len(mr):>3}  BS={sum(1 for r in bs if r.get('type') in BS_KEEP_TYPES):>3}  IS={sum(1 for r in is_ if r.get('type') in IS_KEEP_TYPES):>3}")
        except Exception as exc:
            failures[sid] = f"{type(exc).__name__}: {exc}"
            print(f"  [{idx:02d}/{len(universe)}] {sid} FAILED: {failures[sid]}")

    if failures:
        raise RuntimeError(f"Download failed for {len(failures)} company(ies): {failures}")

    for fname, rows, desc in [
        ("mops_monthly_revenue.csv", mr_rows, "Official MOPS monthly revenue (via FinMind)"),
        ("mops_balance_sheet.csv", bs_rows, "Official MOPS quarterly IFRS balance sheet lines (via FinMind)"),
        ("mops_income_statement.csv", is_rows, "Official MOPS quarterly IFRS income statement lines (via FinMind)"),
    ]:
        df = pd.DataFrame(rows)
        target = raw / fname
        df.to_csv(target, index=False)
        manifest[fname.replace(".csv", "")] = {
            "source": desc,
            "rows": len(df),
            "bytes": target.stat().st_size,
            "sha256": _sha256_file(target),
            "downloaded_utc": datetime.now(timezone.utc).isoformat(),
        }
        print(f"  Saved {fname:<28} rows={len(df):>6,}  bytes={target.stat().st_size:>10,}")

    (raw / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest
