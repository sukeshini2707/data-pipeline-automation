import unittest

from pipeline.etl import clean_orders
from pipeline.generate_sample_data import generate_sample_orders
from pipeline.kpis import kpi_by_product, kpi_by_region, monthly_kpis


class TestKpis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cleaned, _ = clean_orders(generate_sample_orders(n_rows=300, seed=3))

    def test_region_kpis_sum_to_total(self):
        by_region = kpi_by_region(self.cleaned)
        self.assertAlmostEqual(
            by_region["net_revenue"].sum(),
            round(self.cleaned["net_amount"].sum(), 2),
            places=1,
        )
        self.assertEqual(by_region["orders"].sum(), len(self.cleaned))

    def test_product_kpis_sorted_desc(self):
        by_product = kpi_by_product(self.cleaned)
        revenues = by_product["net_revenue"].tolist()
        self.assertEqual(revenues, sorted(revenues, reverse=True))

    def test_monthly_kpis_cover_months_present(self):
        monthly = monthly_kpis(self.cleaned)
        self.assertEqual(
            set(monthly["order_month"]), set(self.cleaned["order_month"].unique())
        )
        self.assertIn("net_revenue_mom_pct", monthly.columns)


if __name__ == "__main__":
    unittest.main()
