"""Unit tests for the MIS Business Intelligence & Decision Support System."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.analytics import detect_zscore_anomalies, linear_regression_forecast, run_bi_analysis
from src.dashboard import generate_dashboard
from src.database import initialize_database


class TestMISAnalytics(unittest.TestCase):
    def test_linear_regression_exact_line(self) -> None:
        result = linear_regression_forecast([100.0, 120.0, 140.0, 160.0], periods_ahead=2)
        self.assertEqual(result["slope"], 20.0)
        self.assertEqual(result["r_squared"], 1.0)
        self.assertEqual(result["forecast"], [180.0, 200.0])

    def test_zscore_anomaly_detection(self) -> None:
        months = ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05"]
        values = [100.0, 102.0, 98.0, 101.0, 250.0]
        anomalies = detect_zscore_anomalies(months, values, threshold=1.5)
        self.assertEqual(len(anomalies), 1)
        self.assertEqual(anomalies[0]["month"], "2026-05")
        self.assertEqual(anomalies[0]["direction"], "High Spike")

    def test_end_to_end_warehouse_and_dashboard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            db_path = tmp_dir / "test_mis.db"
            html_path = tmp_dir / "dashboard.html"

            initialize_database(db_path, seed=2026)
            report = run_bi_analysis(db_path)

            self.assertEqual(len(report["monthly"]), 12)
            self.assertGreater(report["summary"]["total_revenue"], 0)
            self.assertGreater(report["summary"]["gross_margin_pct"], 0)
            self.assertEqual(len(report["forecast"]["forecast"]), 3)

            share_sum = sum(p["revenue_share_pct"] for p in report["abc_products"])
            self.assertAlmostEqual(share_sum, 100.0, delta=0.5)

            generate_dashboard(report, html_path)
            content = html_path.read_text(encoding="utf-8")
            self.assertIn("Executive Business Intelligence Dashboard", content)
            self.assertIn("revChart", content)


if __name__ == "__main__":
    unittest.main()
