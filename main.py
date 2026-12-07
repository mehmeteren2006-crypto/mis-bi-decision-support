"""CLI entry point for the MIS Business Intelligence & Decision Support System."""

from __future__ import annotations

import json
from pathlib import Path

from src.analytics import run_bi_analysis
from src.dashboard import generate_dashboard
from src.database import initialize_database

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
DIST_DIR = ROOT_DIR / "dist"


def main() -> None:
    db_path = DATA_DIR / "enterprise_mis.db"
    json_path = DIST_DIR / "kpi_report.json"
    dashboard_path = DIST_DIR / "dashboard.html"

    initialize_database(db_path)
    report = run_bi_analysis(db_path)

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    generate_dashboard(report, dashboard_path)

    s = report["summary"]
    print("=== MIS Business Intelligence Executive Summary ===")
    print(f"Annual Revenue     : ${s['total_revenue']:,.2f} ({s['total_orders']} orders)")
    print(f"Gross Profit       : ${s['total_gross_profit']:,.2f} ({s['gross_margin_pct']}% margin)")
    print(f"Net Profit         : ${s['total_net_profit']:,.2f} ({s['net_margin_pct']}% margin)")
    print(f"Q1 2027 Forecast   : {report['forecast']['forecast']} (R²={report['forecast']['r_squared']})")
    print("\nDecision Support Recommendations:")
    for rec in report["recommendations"]:
        print(f" - {rec}")
    print(f"\nArtifacts generated:\n - {db_path}\n - {json_path}\n - {dashboard_path}")


if __name__ == "__main__":
    main()
