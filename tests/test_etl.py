import unittest

import pandas as pd

from pipeline.etl import clean_orders
from pipeline.generate_sample_data import generate_sample_orders


class TestCleanOrders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = generate_sample_orders(n_rows=200, seed=7)
        cls.cleaned, cls.report = clean_orders(cls.raw)

    def test_no_duplicate_order_ids(self):
        self.assertFalse(self.cleaned["order_id"].duplicated().any())

    def test_invalid_rows_quarantined(self):
        self.assertGreaterEqual(self.report["invalid_rows_quarantined"], 3)
        self.assertFalse(self.cleaned["order_id"].str.contains("BAD").any())

    def test_dates_parsed(self):
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(self.cleaned["order_date"]))
        self.assertFalse(self.cleaned["order_date"].isna().any())

    def test_amounts_consistent(self):
        expected_net = (
            self.cleaned["gross_amount"] - self.cleaned["discount_amount"]
        ).round(2)
        pd.testing.assert_series_equal(
            self.cleaned["net_amount"], expected_net, check_names=False
        )

    def test_positive_quantities_only(self):
        self.assertTrue((self.cleaned["quantity"] > 0).all())

    def test_report_accounts_for_rows(self):
        self.assertEqual(self.report["rows_out"], len(self.cleaned))
        self.assertLess(self.report["rows_out"], self.report["rows_in"])


if __name__ == "__main__":
    unittest.main()
