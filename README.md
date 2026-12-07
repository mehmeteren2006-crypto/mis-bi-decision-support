# MIS Business Intelligence & Executive Decision Support System

A lightweight, zero-dependency **Management Information Systems (MIS)** analytics warehouse, SQL KPI engine, statistical forecasting pipeline, and interactive **Executive BI Dashboard** built with **Python 3**, **SQLite (3NF)**, **Analytical SQL (CTEs & Window Functions)**, and **Chart.js**.

Designed to bridge **relational database management, financial & operational KPI governance, and quantitative decision support**.

---

## Architecture

```mermaid
flowchart LR
    A["3NF SQLite Warehouse\n(sql/schema.sql)"] --> B["SQL KPI Engine\n(CTEs + Window Functions)"]
    B --> C["Quantitative Models\n(OLS Forecast, Z-Score, ABC Pareto)"]
    C --> D["JSON Executive Report\n(dist/kpi_report.json)"]
    C --> E["Interactive BI Dashboard\n(dist/dashboard.html)"]
```

## Key Capabilities

- **Normalized 3NF Enterprise Schema (`sql/schema.sql`):** Models `regions`, `categories`, `products`, `customers`, `orders`, `order_items`, and departmental `operating_expenses` with referential integrity and indexing.
- **Analytical SQL Layer (`sql/kpi_queries.sql`):** Computes monthly P&L (Revenue, COGS, Gross Profit, OpEx, Net Profit), Month-over-Month (MoM) growth via `LAG()` window functions, category margin variance vs. targets, and regional/channel performance.
- **Quantitative MIS Models (`src/analytics.py`):**
  - **Ordinary Least Squares (OLS) Forecasting:** Projects Q1 revenue trends with `R²` goodness-of-fit reporting.
  - **ABC Pareto Classification:** Segments product portfolio into Class A (<70% cumulative revenue), Class B (70–90%), and Class C (>90%) for inventory and SLA prioritization.
  - **Statistical Anomaly Detection:** Flags unusual monthly revenue swings via Z-score thresholds.
  - **Automated Decision Support:** Synthesizes executive recommendations directly from margin gaps and Pareto concentration.
- **Interactive Dark-Slate Executive Dashboard (`src/dashboard.py`):** Generates a standalone HTML5/Chart.js report (`dist/dashboard.html`) with KPI cards, revenue/profit/forecast trends, category margin comparisons, regional distribution, and ABC tables.

---

## Quick Start

Requires **Python 3.10+** (standard library only — no external `pip` packages needed).

```bash
# 1. Clone the repository
git clone https://github.com/mehmeteren2006-crypto/mis-bi-decision-support.git
cd mis-bi-decision-support

# 2. Build the SQLite warehouse, run SQL + statistical analytics & generate the dashboard
python main.py

# 3. Run unit tests
python -m unittest discover -s tests -v
```

After running `python main.py`, open `dist/dashboard.html` in any browser to explore the interactive executive dashboard.

---

## Project Structure

```text
mis-bi-decision-support/
├── sql/
│   ├── schema.sql            # 3NF relational database schema
│   └── kpi_queries.sql       # Standalone analytical SQL queries
├── src/
│   ├── database.py           # Schema initialization & deterministic dataset generator
│   ├── analytics.py          # SQL KPI pipeline, ABC Pareto, OLS forecast & Z-score engine
│   └── dashboard.py          # Interactive Chart.js HTML5 dashboard generator
├── tests/
│   └── test_analytics.py     # Unit & end-to-end pipeline verification
├── main.py                   # CLI entry point
├── requirements.txt
└── LICENSE                   # MIT License
```

---

## License

This project is licensed under the [MIT License](LICENSE).
