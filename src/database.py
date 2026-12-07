"""SQLite relational warehouse initialization and deterministic enterprise dataset generator."""

from __future__ import annotations

import random
import sqlite3
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT_DIR / "sql" / "schema.sql"


def initialize_database(db_path: Path, seed: int = 2026) -> None:
    """Create the 3NF schema and seed 12 months of deterministic B2B/enterprise operations data."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    rng = random.Random(seed)
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        regions = [
            (1, "Marmara", "Turkey"),
            (2, "Mediterranean", "Turkey"),
            (3, "Central Anatolia", "Turkey"),
            (4, "Aegean", "Turkey"),
            (5, "DACH (EU)", "Germany"),
        ]
        conn.executemany("INSERT INTO regions VALUES (?, ?, ?)", regions)

        categories = [
            (1, "Enterprise Cloud & SaaS", 68.0),
            (2, "Industrial IoT Hardware", 36.0),
            (3, "AI Automation Modules", 74.0),
            (4, "IT Advisory & Integration", 58.0),
        ]
        conn.executemany("INSERT INTO categories VALUES (?, ?, ?)", categories)

        products = [
            (1, "CLD-ERP-01", "Cloud ERP Core Suite", 1, 1800.0, 5600.0, 999),
            (2, "CLD-BI-02", "Executive BI Connector", 1, 950.0, 3200.0, 999),
            (3, "CLD-SEC-03", "Zero-Trust Identity Gateway", 1, 700.0, 2150.0, 999),
            (4, "IOT-SNS-04", "Smart Telemetry Sensor Array", 2, 1250.0, 1980.0, 145),
            (5, "IOT-GTW-05", "Edge Industrial Gateway", 2, 2100.0, 3350.0, 82),
            (6, "IOT-PWR-06", "Energy Metering Controller", 2, 640.0, 1020.0, 210),
            (7, "AI-DOC-07", "Intelligent Document Pipeline", 3, 1100.0, 4600.0, 999),
            (8, "AI-SCH-08", "AI Automated Scheduling Engine", 3, 750.0, 3100.0, 999),
            (9, "AI-FRD-09", "Predictive Anomaly Detector", 3, 1400.0, 5400.0, 999),
            (10, "ADV-MIG-10", "ERP Migration & Architecture", 4, 1600.0, 3900.0, 999),
            (11, "ADV-AUD-11", "Database Optimization Audit", 4, 850.0, 2100.0, 999),
            (12, "ADV-TRN-12", "MIS Executive Enablement", 4, 480.0, 1250.0, 999),
        ]
        conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?)", products)

        segments = ["Enterprise", "SMB", "Public Sector"]
        segment_weights = [0.45, 0.40, 0.15]
        months = [f"2026-{m:02d}" for m in range(1, 13)]

        customers = []
        for cid in range(1, 46):
            region_id = rng.choices([1, 2, 3, 4, 5], weights=[0.32, 0.22, 0.18, 0.14, 0.14])[0]
            segment = rng.choices(segments, weights=segment_weights)[0]
            acq_month = rng.choice(months[:6])
            customers.append((cid, f"Client Corp #{cid:02d}", segment, region_id, acq_month))
        conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", customers)

        product_map = {p[0]: (p[4], p[5]) for p in products}
        product_ids = list(product_map.keys())
        product_weights = [18, 15, 11, 8, 6, 5, 16, 14, 12, 7, 5, 4]
        channels = ["Direct B2B", "Partner", "Digital Portal"]
        channel_weights = [0.50, 0.28, 0.22]

        order_id = 1
        item_id = 1
        orders_rows = []
        items_rows = []
        expense_rows = []
        expense_id = 1

        # Simulate realistic upward trend + Q4 seasonal expansion
        for idx, month in enumerate(months):
            base_orders = 28 + int(idx * 2.4) + (6 if idx >= 9 else 0)
            month_order_count = base_orders + rng.randint(-2, 4)

            for _ in range(month_order_count):
                customer_id = rng.randint(1, 45)
                day = rng.randint(1, 28)
                order_date = f"{month}-{day:02d}"
                channel = rng.choices(channels, weights=channel_weights)[0]
                status = "Refunded" if rng.random() < 0.04 else "Completed"
                orders_rows.append((order_id, customer_id, order_date, month, channel, status))

                num_lines = rng.choices([1, 2, 3], weights=[0.55, 0.32, 0.13])[0]
                chosen_products = rng.choices(product_ids, weights=product_weights, k=num_lines)
                for pid in chosen_products:
                    unit_cost, unit_price = product_map[pid]
                    qty = rng.choices([1, 2, 3, 4], weights=[0.55, 0.27, 0.12, 0.06])[0]
                    discount = rng.choices([0.0, 0.05, 0.10, 0.15], weights=[0.58, 0.24, 0.12, 0.06])[0]
                    items_rows.append((item_id, order_id, pid, qty, unit_price, unit_cost, discount))
                    item_id += 1

                order_id += 1

            # Monthly departmental operating expenses (OpEx)
            dept_budgets = [
                ("R&D Engineering", 42000.0 + idx * 650.0 + rng.uniform(-1200, 1200)),
                ("Cloud Infrastructure", 16500.0 + idx * 480.0 + rng.uniform(-500, 700)),
                ("Sales & Marketing", 24000.0 + idx * 520.0 + rng.uniform(-900, 1400)),
                ("Operations & G&A", 18500.0 + idx * 250.0 + rng.uniform(-400, 600)),
            ]
            for dept, amt in dept_budgets:
                expense_rows.append((expense_id, month, dept, round(amt, 2)))
                expense_id += 1

        conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", orders_rows)
        conn.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?, ?, ?)", items_rows)
        conn.executemany("INSERT INTO operating_expenses VALUES (?, ?, ?, ?)", expense_rows)
        conn.commit()
    finally:
        conn.close()
