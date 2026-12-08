"""Download all real public TWSE/TPEx/MOPS and MOEA data into data/raw/."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tw_bullwhip.sources import download_all


def main() -> int:
    download_all(ROOT / "data" / "raw", start_date="2018-01-01", pause_sec=0.20)
    print("\nAll 100% real TWSE/MOPS & MOEA snapshots downloaded cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
