"""Quantitative MIS & Business Intelligence analytics engine (SQL + Statistics + Forecasting)."""

from __future__ import annotations

import sqlite3
import statistics
from pathlib import Path
from typing import Any


def linear_regression_forecast(values: list[float], periods_ahead: int = 3) -> dict[str, Any]:
    """Compute Ordinary Least Squares (OLS) linear trend and forecast future periods."""
    n = len(values)
    if n < 2:
        return {"slope": 0.0, "intercept": values[0] if values else 0.0, "r_squared": 0.0, "forecast": []}

    xs = list(range(1, n + 1))
    mean_x = statistics.fmean(xs)
    mean_y = statistics.fmean(values)

    ss_xx = sum((x - mean_x) ** 2 for x in xs)
    ss_xy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, values))
    slope = ss_xy / ss_xx if ss_xx else 0.0
    intercept = mean_y - slope * mean_x

    predicted = [intercept + slope * x for x in xs]
    ss_res = sum((y - y_hat) ** 2 for y, y_hat in zip(values, predicted))
    ss_tot = sum((y - mean_y) ** 2 for y in values)
    r_squared = 1.0 - (ss_res / ss_tot) if ss_tot else 0.0

    forecast = [round(intercept + slope * (n + step), 2) for step in range(1, periods_ahead + 1)]
    return {
        "slope": round(slope, 2),
        "intercept": round(intercept, 2),
        "r_squared": round(max(0.0, min(1.0, r_squared)), 4),
        "forecast": forecast,
    }


def detect_zscore_anomalies(months: list[str], values: list[float], threshold: float = 1.65) -> list[dict[str, Any]]:
    """Flag statistically significant revenue deviations using standard Z-scores."""
    if len(values) < 3:
        return []
    mean_val = statistics.fmean(values)
    stdev_val = statistics.stdev(values)
    if stdev_val == 0:
        return []

    anomalies = []
    for month, val in zip(months, values):
        z = (val - mean_val) / stdev_val
        if abs(z) >= threshold:
            anomalies.append({
                "month": month,
                "value": round(val, 2),
                "z_score": round(z, 2),
                "direction": "High Spike" if z > 0 else "Low Dip",
            })
    return anomalies


def run_bi_analysis(db_path: Path) -> dict[str, Any]:
    """Execute SQL KPI pipelines and statistical models against the SQLite warehouse."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()

        # 1. Monthly P&L & Growth (CTE + Window LAG)
        monthly_rows = [
            dict(row)
            for row in cur.execute(
                """
                WITH monthly_sales AS (
                    SELECT
                        o.order_month,
                        COUNT(DISTINCT o.order_id) AS order_count,
                        COUNT(DISTINCT o.customer_id) AS active_customers,
                        ROUND(SUM(oi.quantity * oi.unit_price * (1.0 - oi.discount_pct)), 2) AS revenue,
                        ROUND(SUM(oi.quantity * oi.unit_cost), 2) AS cogs
                    FROM orders o
                    JOIN order_items oi ON oi.order_id = o.order_id
                    WHERE o.status = 'Completed'
                    GROUP BY o.order_month
                ),
                monthly_opex AS (
                    SELECT expense_month, ROUND(SUM(amount), 2) AS opex
                    FROM operating_expenses
                    GROUP BY expense_month
                )
                SELECT
                    ms.order_month,
                    ms.order_count,
                    ms.active_customers,
                    ms.revenue,
                    ms.cogs,
                    ROUND(ms.revenue - ms.cogs, 2) AS gross_profit,
                    COALESCE(mo.opex, 0.0) AS opex,
                    ROUND((ms.revenue - ms.cogs) - COALESCE(mo.opex, 0.0), 2) AS net_profit,
                    ROUND(100.0 * (ms.revenue - ms.cogs) / NULLIF(ms.revenue, 0), 2) AS gross_margin_pct,
                    ROUND(
                        100.0 * (ms.revenue - LAG(ms.revenue) OVER (ORDER BY ms.order_month))
                        / NULLIF(LAG(ms.revenue) OVER (ORDER BY ms.order_month), 0),
                        2
                    ) AS mom_growth_pct
                FROM monthly_sales ms
                LEFT JOIN monthly_opex mo ON mo.expense_month = ms.order_month
                ORDER BY ms.order_month
                """
            ).fetchall()
        ]

        # 2. Category Margin vs Target
        category_rows = [
            dict(row)
            for row in cur.execute(
                """
                SELECT
                    c.category_name,
                    c.target_margin_pct,
                    SUM(oi.quantity) AS units_sold,
                    ROUND(SUM(oi.quantity * oi.unit_price * (1.0 - oi.discount_pct)), 2) AS revenue,
                    ROUND(SUM(oi.quantity * (oi.unit_price * (1.0 - oi.discount_pct) - oi.unit_cost)), 2) AS gross_profit,
                    ROUND(
                        100.0 * SUM(oi.quantity * (oi.unit_price * (1.0 - oi.discount_pct) - oi.unit_cost))
                        / NULLIF(SUM(oi.quantity * oi.unit_price * (1.0 - oi.discount_pct)), 0),
                        2
                    ) AS actual_margin_pct
                FROM order_items oi
                JOIN orders o ON o.order_id = oi.order_id
                JOIN products p ON p.product_id = oi.product_id
                JOIN categories c ON c.category_id = p.category_id
                WHERE o.status = 'Completed'
                GROUP BY c.category_id, c.category_name, c.target_margin_pct
                ORDER BY revenue DESC
                """
            ).fetchall()
        ]

        # 3. Regional Revenue Breakdown
        regional_rows = [
            dict(row)
            for row in cur.execute(
                """
                SELECT
                    r.region_name,
                    COUNT(DISTINCT o.order_id) AS orders_count,
                    ROUND(SUM(oi.quantity * oi.unit_price * (1.0 - oi.discount_pct)), 2) AS revenue
                FROM orders o
                JOIN customers cu ON cu.customer_id = o.customer_id
                JOIN regions r ON r.region_id = cu.region_id
                JOIN order_items oi ON oi.order_id = o.order_id
                WHERE o.status = 'Completed'
                GROUP BY r.region_name
                ORDER BY revenue DESC
                """
            ).fetchall()
        ]

        # 4. Channel Performance & Refund Rate
        channel_rows = [
            dict(row)
            for row in cur.execute(
                """
                SELECT
                    o.channel,
                    COUNT(DISTINCT o.order_id) AS total_orders,
                    ROUND(100.0 * SUM(CASE WHEN o.status = 'Refunded' THEN 1 ELSE 0 END) / COUNT(*), 2) AS refund_rate_pct,
                    ROUND(SUM(CASE WHEN o.status = 'Completed' THEN oi.quantity * oi.unit_price * (1.0 - oi.discount_pct) ELSE 0 END), 2) AS net_revenue
                FROM orders o
                JOIN order_items oi ON oi.order_id = o.order_id
                GROUP BY o.channel
                ORDER BY net_revenue DESC
                """
            ).fetchall()
        ]

        # 5. ABC Pareto Product Classification (Inventory & Revenue Value Tiering)
        product_rows = [
            dict(row)
            for row in cur.execute(
                """
                SELECT
                    p.sku,
                    p.product_name,
                    c.category_name,
                    SUM(oi.quantity) AS units_sold,
                    ROUND(SUM(oi.quantity * oi.unit_price * (1.0 - oi.discount_pct)), 2) AS revenue
                FROM order_items oi
                JOIN orders o ON o.order_id = oi.order_id
                JOIN products p ON p.product_id = oi.product_id
                JOIN categories c ON c.category_id = p.category_id
                WHERE o.status = 'Completed'
                GROUP BY p.product_id, p.sku, p.product_name, c.category_name
                ORDER BY revenue DESC
                """
            ).fetchall()
        ]

        total_product_revenue = sum(r["revenue"] for r in product_rows) or 1.0
        cumulative_pct = 0.0
        abc_products = []
        for row in product_rows:
            share_pct = round(100.0 * row["revenue"] / total_product_revenue, 2)
            prev_cum = cumulative_pct
            cumulative_pct = round(cumulative_pct + share_pct, 2)
            if prev_cum < 70.0:
                abc_class = "A"
            elif prev_cum < 90.0:
                abc_class = "B"
            else:
                abc_class = "C"
            abc_products.append({
                **row,
                "revenue_share_pct": share_pct,
                "cumulative_pct": min(100.0, cumulative_pct),
                "abc_class": abc_class,
            })

        # Executive KPI Rollups
        total_revenue = round(sum(r["revenue"] for r in monthly_rows), 2)
        total_cogs = round(sum(r["cogs"] for r in monthly_rows), 2)
        total_gross_profit = round(total_revenue - total_cogs, 2)
        total_opex = round(sum(r["opex"] for r in monthly_rows), 2)
        total_net_profit = round(total_gross_profit - total_opex, 2)
        total_orders = sum(r["order_count"] for r in monthly_rows)
        avg_order_value = round(total_revenue / total_orders, 2) if total_orders else 0.0
        gross_margin_pct = round(100.0 * total_gross_profit / total_revenue, 2) if total_revenue else 0.0
        net_margin_pct = round(100.0 * total_net_profit / total_revenue, 2) if total_revenue else 0.0
        opex_ratio_pct = round(100.0 * total_opex / total_revenue, 2) if total_revenue else 0.0

        # Statistical Forecasting & Anomaly Detection
        months_list = [r["order_month"] for r in monthly_rows]
        revenues_list = [r["revenue"] for r in monthly_rows]
        forecast_model = linear_regression_forecast(revenues_list, periods_ahead=3)
        forecast_months = ["2027-01", "2027-02", "2027-03"]
        anomalies = detect_zscore_anomalies(months_list, revenues_list)

        # Decision Support Recommendations
        recommendations = []
        for cat in category_rows:
            gap = round(cat["actual_margin_pct"] - cat["target_margin_pct"], 2)
            if gap < 0:
                recommendations.append(
                    f"Margin Alert ({cat['category_name']}): Actual margin ({cat['actual_margin_pct']}%) is {abs(gap)}pp below target ({cat['target_margin_pct']}%). Review discount bands."
                )
        class_a_count = sum(1 for p in abc_products if p["abc_class"] == "A")
        class_a_share = round(sum(p["revenue_share_pct"] for p in abc_products if p["abc_class"] == "A"), 1)
        recommendations.append(
            f"ABC Pareto Focus: Top {class_a_count} Class-A products generate {class_a_share}% of annual revenue — prioritize SLA and capacity allocation."
        )
        recommendations.append(
            f"Q1 2027 Forecast: OLS trend (R²={forecast_model['r_squared']}) projects ${sum(forecast_model['forecast']):,.0f} next-quarter revenue (+${forecast_model['slope']:,.0f}/month slope)."
        )

        return {
            "summary": {
                "total_revenue": total_revenue,
                "total_cogs": total_cogs,
                "total_gross_profit": total_gross_profit,
                "total_opex": total_opex,
                "total_net_profit": total_net_profit,
                "total_orders": total_orders,
                "avg_order_value": avg_order_value,
                "gross_margin_pct": gross_margin_pct,
                "net_margin_pct": net_margin_pct,
                "opex_ratio_pct": opex_ratio_pct,
            },
            "monthly": monthly_rows,
            "categories": category_rows,
            "regions": regional_rows,
            "channels": channel_rows,
            "abc_products": abc_products,
            "forecast": {
                **forecast_model,
                "months": forecast_months,
            },
            "anomalies": anomalies,
            "recommendations": recommendations,
        }
    finally:
        conn.close()
