-- Analytical SQL Queries for Executive KPI & Decision Support

-- 1. Monthly Revenue, COGS, Gross Profit, Operating Expenses & Net Profit (CTE + Window MoM Growth)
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
    SELECT
        expense_month,
        ROUND(SUM(amount), 2) AS opex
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
ORDER BY ms.order_month;

-- 2. Category Profitability vs. Target Margin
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
ORDER BY revenue DESC;

-- 3. Regional & Segment Revenue Contribution
SELECT
    r.region_name,
    cu.segment,
    COUNT(DISTINCT o.order_id) AS orders_count,
    ROUND(SUM(oi.quantity * oi.unit_price * (1.0 - oi.discount_pct)), 2) AS revenue
FROM orders o
JOIN customers cu ON cu.customer_id = o.customer_id
JOIN regions r ON r.region_id = cu.region_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
GROUP BY r.region_name, cu.segment
ORDER BY revenue DESC;
