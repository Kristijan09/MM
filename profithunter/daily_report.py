"""Generate a dated report from stored observations (no web scraping or data refresh)."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from profithunter.database import Database
from profithunter.discovery import build_opportunity_frame
from profithunter.reporting import export_csv, export_excel


def main() -> None:
    parser = argparse.ArgumentParser(description="Export a daily report from the current local ProfitHunter database.")
    parser.add_argument("--output-dir", type=Path, default=Path("reports"), help="Directory for dated CSV and Excel reports.")
    parser.add_argument("--db", type=Path, default=None, help="Optional SQLite path; otherwise uses PROFITHUNTER_DB/default.")
    args = parser.parse_args()

    database = Database(args.db)
    database.initialize()
    products = build_opportunity_frame(database.list_products())
    prices = database.price_history()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / f"profithunter_{stamp}.csv").write_text(export_csv(products), encoding="utf-8-sig", newline="")
    (args.output_dir / f"profithunter_{stamp}.xlsx").write_bytes(export_excel(products, prices))
    print(f"Exported {len(products)} stored products to {args.output_dir.resolve()}; no external data was fetched.")


if __name__ == "__main__":
    main()