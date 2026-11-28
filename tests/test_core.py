from __future__ import annotations

import tempfile
import unittest
from io import StringIO
from pathlib import Path

import pandas as pd

from profithunter.calculator import calculate_profit
from profithunter.database import Database
from profithunter.discovery import build_opportunity_frame
from profithunter.ingestion import import_products_csv
from profithunter.scoring import score_opportunity
from profithunter.reporting import export_excel


class CalculatorTests(unittest.TestCase):
    def test_profit_and_break_even_include_all_user_costs(self):
        result = calculate_profit(100, 40, 0.10, 0.03, 5, 10, 0.05)
        self.assertAlmostEqual(result["net_profit"], 27)
        self.assertAlmostEqual(result["net_margin_pct"], 27)
        self.assertAlmostEqual(result["break_even_price"], 55 / 0.82)
        self.assertAlmostEqual(result["total_cost"], 73)

    def test_incomplete_cost_inputs_do_not_create_profit_estimates(self):
        result = calculate_profit(25, None, 0, 0, 0, 0, 0)
        self.assertIsNone(result["net_profit"])
        self.assertIsNone(result["break_even_price"])

    def test_rates_over_one_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_profit(10, 2, 1.01, 0, 0, 0, 0)

    def test_nonpositive_fee_room_has_no_break_even_price(self):
        result = calculate_profit(10, 2, 0.5, 0.5, 0, 0, 0)
        self.assertIsNone(result["break_even_price"])


class ScoringTests(unittest.TestCase):
    def test_maximum_ratings_produce_one_hundred_points(self):
        product = {
            "demand_score": 100, "competition_score": 0, "trend_score": 100,
            "sourcing_score": 100, "accessibility_score": 100,
        }
        score, explanation = score_opportunity(product, 50)
        self.assertEqual(score, 100)
        self.assertIn("competition", explanation)
        self.assertIn("not a sales forecast", explanation)

    def test_missing_evidence_is_not_partially_ranked(self):
        score, explanation = score_opportunity({"demand_score": 100}, 50)
        self.assertIsNone(score)
        self.assertIn("Not scored", explanation)


class StorageAndReportingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Database(Path(self.temp_dir.name) / "test.db")
        self.database.initialize()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_csv_import_price_history_and_nulls(self):
        products_csv = StringIO(
            "sku,title,supplier_price,selling_price,transaction_fee_rate,processing_fee_rate,shipping_cost,ad_cost,tax_rate,demand_score,competition_score,trend_score,sourcing_score,accessibility_score,estimated_monthly_units\n"
            "A1,Desk lamp,12,30,0.1,0.03,4,2,0,80,40,70,80,60,10\n"
            "A2,Unknown costs,,,,,,,,,,,,,,\n"
        )
        self.assertEqual(import_products_csv(self.database, products_csv), 2)
        frame = build_opportunity_frame(self.database.list_products()).set_index("sku")
        self.assertAlmostEqual(frame.loc["A1", "net_profit"], 8.1)
        self.assertAlmostEqual(frame.loc["A1", "estimated_monthly_revenue"], 300)
        self.assertTrue(pd.isna(frame.loc["A2", "net_profit"]))
        self.assertTrue(pd.isna(frame.loc["A2", "opportunity_score"]))

        prices = StringIO("sku,captured_at,supplier_price,selling_price,source_label,source_url\nA1,2026-11-28,12,30,manual,https://example.com/item\n")
        self.assertEqual(self.database.import_price_updates(prices), 1)
        self.assertEqual(len(self.database.price_history("A1")), 1)
        workbook = export_excel(frame.reset_index(), self.database.price_history())
        self.assertTrue(workbook.startswith(b"PK"))

    def test_price_import_rejects_unknown_sku(self):
        price_csv = StringIO("sku,captured_at,supplier_price\nMISSING,2026-11-28,5\n")
        with self.assertRaisesRegex(ValueError, "Unknown SKU"):
            self.database.import_price_updates(price_csv)


if __name__ == "__main__":
    unittest.main()