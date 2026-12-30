import tempfile
import unittest
from pathlib import Path

from pipeline.db import query_sqlite
from run_pipeline import run


class TestPipelineEndToEnd(unittest.TestCase):
    def test_run_writes_outputs_and_db_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            report = run(rows=150, output_dir=out)

            for name in [
                "cleaned_orders.csv", "kpi_by_region.csv", "kpi_by_product.csv",
                "kpi_by_channel.csv", "monthly_kpis.csv",
                "data_quality_report.json", "orders.db",
            ]:
                self.assertTrue((out / name).exists(), f"missing {name}")

            # SQL KPI agrees with the pipeline's cleaned row count
            result = query_sqlite(
                out / "orders.db",
                "SELECT COUNT(*) AS n, ROUND(SUM(net_amount), 2) AS total FROM orders",
            )
            self.assertEqual(int(result.loc[0, "n"]), report["rows_out"])
            self.assertEqual(
                int(result.loc[0, "n"]), report["rows_loaded_to_sqlite"]
            )


if __name__ == "__main__":
    unittest.main()
