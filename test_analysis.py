import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from analysis import build_summaries, load_data, run_analysis


class AnalysisTests(unittest.TestCase):
    def write_csv(self, directory: str, content: str) -> Path:
        path = Path(directory) / "sales.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def test_load_calculates_revenue_and_month(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_csv(
                tmp,
                "date,order_id,product,quantity,unit_price\n"
                "2026-01-01,1,Book,2,5\n",
            )
            df = load_data(path)
            self.assertEqual(float(df.iloc[0]["revenue"]), 10.0)
            self.assertEqual(df.iloc[0]["month"], "2026-01")

    def test_load_filters_invalid_transactions(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_csv(
                tmp,
                "date,order_id,product,quantity,unit_price\n"
                "2026-01-01,1,Book,2,5\n"
                "invalid,2,Pen,1,2\n"
                "2026-01-03,3,Bag,-1,10\n",
            )
            df = load_data(path)
            self.assertEqual(len(df), 1)

    def test_rejects_empty_or_invalid_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = self.write_csv(tmp, "date,order_id,product,quantity,unit_price\n")
            with self.assertRaisesRegex(ValueError, "no records"):
                load_data(empty)
            bad = self.write_csv(tmp, "date,order_id,product\n2026-01-01,1,Book\n")
            with self.assertRaisesRegex(ValueError, "Missing required"):
                load_data(bad)

    def test_metrics_and_grouping(self):
        df = pd.DataFrame({
            "order_id": ["1", "1", "2"],
            "product": ["A", "B", "A"],
            "quantity": [2, 1, 1],
            "revenue": [10.0, 5.0, 5.0],
            "month": ["2026-01", "2026-01", "2026-02"],
            "date": pd.to_datetime(["2026-01-01", "2026-01-01", "2026-02-01"]),
            "unit_price": [5, 5, 5],
        })
        products, months, metrics = build_summaries(df)
        self.assertEqual(metrics["total_revenue"], 20.0)
        self.assertEqual(metrics["average_transaction_value"], 10.0)
        self.assertEqual(metrics["transactions"], 2)
        self.assertEqual(metrics["top_product_by_revenue"], "A")
        self.assertEqual(len(products), 2)
        self.assertEqual(len(months), 2)

    def test_end_to_end_creates_csv_json_and_charts(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "output"
            metrics = run_analysis(
                Path(__file__).parent / "data" / "sales.csv",
                output,
                top_n=3,
            )
            self.assertGreater(metrics["total_revenue"], 0)
            for name in (
                "revenue_by_product.csv",
                "revenue_by_month.csv",
                "key_metrics.csv",
                "key_metrics.json",
                "monthly_revenue.png",
                "revenue_by_product.png",
            ):
                self.assertTrue((output / name).is_file(), name)
            loaded = json.loads((output / "key_metrics.json").read_text(encoding="utf-8"))
            self.assertEqual(loaded["transactions"], metrics["transactions"])


if __name__ == "__main__":
    unittest.main()
