import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from budget_manager import analysis, cli
from budget_manager.validation import ValidationError


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.sample = ROOT / "data" / "practice_ii_transactions.csv"
        self.transactions, self.errors = analysis.load_transactions(self.sample)

    def test_summary_separates_currencies_and_months(self):
        self.assertEqual(self.errors, [])
        overview = analysis.totals(self.transactions, ["currency"]).set_index("currency")
        self.assertEqual(overview.loc["EUR"].tolist(), [16, 2490, 1355, 1135])
        self.assertEqual(overview.loc["USD"].tolist(), [4, 250, 85, 165])
        monthly = analysis.totals(self.transactions, ["currency", "month"])
        self.assertEqual(monthly["balance"].tolist(), [575, 560, 75, 90])
        ranking = analysis.category_ranking(self.transactions)
        eur_ranking = ranking[ranking["currency"] == "EUR"]
        self.assertEqual(eur_ranking["category"].tolist(), ["rent", "food", "leisure", "transport"])
        self.assertEqual(eur_ranking["percentage"].iloc[0], 73.80)

    def test_month_and_category_filter(self):
        result = analysis.filter_transactions(self.transactions, "2026-11", "food")
        self.assertEqual(result["id"].tolist(), ["T013", "T015"])
        self.assertEqual(result["amount"].sum(), 120)

    def test_zero_expenses_shows_na(self):
        result = analysis.filter_transactions(self.transactions, category="salary")
        self.assertTrue(analysis.category_ranking(result).empty)
        output = io.StringIO()
        with redirect_stdout(output):
            cli.main(["analyse", str(self.sample), "--category", "salary"])
        self.assertIn("EUR: N/A (no expenses)", output.getvalue())

    def test_invalid_records_are_reported(self):
        path = ROOT / "data" / "practice_ii_invalid.csv"
        original = path.read_bytes()
        valid, errors = analysis.load_transactions(path)
        self.assertEqual(valid["id"].tolist(), ["T005"])
        self.assertEqual(len(errors), 5)
        for error, expected in zip(errors, ["duplicate ID", "duplicate ID", "date",
                                            "finite", "rounds to zero"]):
            self.assertIn(expected, error)
        self.assertEqual(path.read_bytes(), original)

    def test_export_and_read_back(self):
        with tempfile.TemporaryDirectory() as directory:
            monthly, categories = analysis.export_reports(self.transactions, directory)
            self.assertEqual(pd.read_csv(monthly).iloc[0].tolist(),
                             ["EUR", "2026-10", 8, 1250, 675, 575])
            self.assertEqual(pd.read_csv(categories).iloc[0].tolist(),
                             ["EUR", "rent", 1000, 73.80])
            with self.assertRaisesRegex(ValidationError, "already exists"):
                analysis.export_reports(self.transactions, directory)

    def test_missing_and_empty_files(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "transactions.csv"
            with self.assertRaisesRegex(ValidationError, "not found"):
                analysis.load_transactions(source)
            source.write_text("id,date,kind,category,amount,currency\n")
            with self.assertRaisesRegex(ValidationError, "no transactions"):
                analysis.load_transactions(source)
            source.write_text("id,date\n")
            with self.assertRaisesRegex(ValidationError, "Missing columns"):
                analysis.load_transactions(source)


if __name__ == "__main__":
    unittest.main()
