"""SQLite storage for product assumptions and attributable price observations."""

from __future__ import annotations

import csv
import math
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator, TextIO

import pandas as pd


PRODUCT_FIELDS = (
    "sku", "title", "category", "marketplace", "supplier", "supplier_url", "marketplace_url",
    "inventory_model", "supplier_price", "selling_price", "transaction_fee_rate", "processing_fee_rate",
    "shipping_cost", "ad_cost", "tax_rate", "estimated_monthly_units", "demand_score",
    "competition_score", "trend_score", "sourcing_score", "accessibility_score", "source_label",
    "source_url", "observed_at", "notes",
)

NUMERIC_FIELDS = {
    "supplier_price", "selling_price", "transaction_fee_rate", "processing_fee_rate", "shipping_cost",
    "ad_cost", "tax_rate", "estimated_monthly_units", "demand_score", "competition_score", "trend_score",
    "sourcing_score", "accessibility_score",
}
SCORE_FIELDS = {"demand_score", "competition_score", "trend_score", "sourcing_score", "accessibility_score"}
TEXT_FIELDS = set(PRODUCT_FIELDS) - NUMERIC_FIELDS


class Database:
    """Small SQLite repository. Default DB can be overridden with PROFITHUNTER_DB."""

    def __init__(self, path: str | Path | None = None):
        configured_path = path or os.environ.get("PROFITHUNTER_DB")
        self.path = Path(configured_path) if configured_path else Path(__file__).resolve().parent.parent / "data" / "profithunter.db"

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS products (
                    sku TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    category TEXT,
                    marketplace TEXT,
                    supplier TEXT,
                    supplier_url TEXT,
                    marketplace_url TEXT,
                    inventory_model TEXT,
                    supplier_price REAL,
                    selling_price REAL,
                    transaction_fee_rate REAL,
                    processing_fee_rate REAL,
                    shipping_cost REAL,
                    ad_cost REAL,
                    tax_rate REAL,
                    estimated_monthly_units REAL,
                    demand_score REAL,
                    competition_score REAL,
                    trend_score REAL,
                    sourcing_score REAL,
                    accessibility_score REAL,
                    source_label TEXT,
                    source_url TEXT,
                    observed_at TEXT,
                    notes TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )
            connection.execute(
                """CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku TEXT NOT NULL REFERENCES products(sku) ON DELETE CASCADE,
                    captured_at TEXT NOT NULL,
                    supplier_price REAL,
                    selling_price REAL,
                    source_label TEXT,
                    source_url TEXT
                )"""
            )
            connection.execute("CREATE INDEX IF NOT EXISTS idx_price_history_sku_date ON price_history(sku, captured_at)")

    @staticmethod
    def _clean_product(row: dict[str, object]) -> dict[str, object]:
        clean: dict[str, object] = {}
        for field in PRODUCT_FIELDS:
            value = row.get(field)
            if value is None or (isinstance(value, str) and not value.strip()):
                clean[field] = None
            elif field in NUMERIC_FIELDS:
                try:
                    numeric = float(value)
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"{field} must be a number; received {value!r}.") from exc
                if not math.isfinite(numeric) or numeric < 0:
                    raise ValueError(f"{field} must be a finite, non-negative number.")
                if field in SCORE_FIELDS and numeric > 100:
                    raise ValueError(f"{field} must be between 0 and 100.")
                if field.endswith("_rate") and numeric > 1:
                    raise ValueError(f"{field} must be a fraction between 0 and 1 (for example 0.1 for 10%).")
                clean[field] = numeric
            else:
                clean[field] = str(value).strip()
        if not clean["sku"] or not clean["title"]:
            raise ValueError("Every product must include a non-empty sku and title.")
        if clean["observed_at"]:
            try:
                datetime.fromisoformat(str(clean["observed_at"]).replace("Z", "+00:00"))
            except ValueError as exc:
                raise ValueError("observed_at must be an ISO date or datetime.") from exc
        return clean

    def upsert_products(self, rows: list[dict[str, object]]) -> int:
        if not rows:
            return 0
        clean_rows = [self._clean_product(row) for row in rows]
        fields = list(PRODUCT_FIELDS)
        placeholders = ", ".join("?" for _ in fields)
        updates = ", ".join(f"{field} = excluded.{field}" for field in fields if field != "sku")
        query = (
            f"INSERT INTO products ({', '.join(fields)}) VALUES ({placeholders}) "
            f"ON CONFLICT(sku) DO UPDATE SET {updates}, updated_at = CURRENT_TIMESTAMP"
        )
        with self._connect() as connection:
            connection.executemany(query, [[row[field] for field in fields] for row in clean_rows])
        return len(clean_rows)

    def list_products(self) -> pd.DataFrame:
        with self._connect() as connection:
            return pd.read_sql_query("SELECT * FROM products ORDER BY title COLLATE NOCASE", connection)

    def price_history(self, sku: str | None = None) -> pd.DataFrame:
        query = "SELECT * FROM price_history"
        parameters: tuple[str, ...] = ()
        if sku is not None:
            query += " WHERE sku = ?"
            parameters = (sku,)
        query += " ORDER BY captured_at, id"
        with self._connect() as connection:
            return pd.read_sql_query(query, connection, params=parameters)

    def import_price_updates(self, source: TextIO) -> int:
        reader = csv.DictReader(source)
        required = {"sku", "captured_at"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("Price CSV must include sku and captured_at columns.")
        count = 0
        with self._connect() as connection:
            for row in reader:
                sku = (row.get("sku") or "").strip()
                raw_date = (row.get("captured_at") or "").strip()
                if not sku or not raw_date:
                    raise ValueError("Each price row requires sku and captured_at.")
                try:
                    captured_at = datetime.fromisoformat(raw_date.replace("Z", "+00:00")).isoformat()
                except ValueError as exc:
                    raise ValueError(f"captured_at must be an ISO date or datetime: {raw_date!r}.") from exc
                prices: dict[str, float | None] = {}
                for field in ("supplier_price", "selling_price"):
                    value = (row.get(field) or "").strip()
                    try:
                        price = float(value) if value else None
                    except ValueError as exc:
                        raise ValueError(f"{field} must be a number when provided.") from exc
                    if price is not None and (not math.isfinite(price) or price < 0):
                        raise ValueError(f"{field} must be finite and non-negative.")
                    prices[field] = price
                if prices["supplier_price"] is None and prices["selling_price"] is None:
                    raise ValueError("Each price row needs supplier_price or selling_price.")
                exists = connection.execute("SELECT 1 FROM products WHERE sku = ?", (sku,)).fetchone()
                if exists is None:
                    raise ValueError(f"Unknown SKU in price history: {sku!r}. Import the product first.")
                connection.execute(
                    """INSERT INTO price_history
                       (sku, captured_at, supplier_price, selling_price, source_label, source_url)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (sku, captured_at, prices["supplier_price"], prices["selling_price"],
                     (row.get("source_label") or "").strip() or None,
                     (row.get("source_url") or "").strip() or None),
                )
                count += 1
        return count