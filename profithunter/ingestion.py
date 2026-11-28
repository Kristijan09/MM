"""Import user-provided product observations from CSV files."""

from __future__ import annotations

import csv
from io import StringIO
from typing import TextIO

from profithunter.database import PRODUCT_FIELDS, Database


def product_template_csv() -> str:
    """Return a blank CSV template with documented input field names."""
    output = StringIO()
    csv.writer(output).writerow(PRODUCT_FIELDS)
    return output.getvalue()


def import_products_csv(database: Database, source: TextIO) -> int:
    """Import product rows; only sku and title are required."""
    reader = csv.DictReader(source)
    if not reader.fieldnames or not {"sku", "title"}.issubset(reader.fieldnames):
        raise ValueError("Product CSV must include sku and title columns. Download the template for all supported fields.")
    rows = [{field: row.get(field) for field in PRODUCT_FIELDS} for row in reader]
    if not rows:
        raise ValueError("The product CSV contains no data rows.")
    return database.upsert_products(rows)