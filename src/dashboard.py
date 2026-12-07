"""Interactive Dark-Slate Executive BI Dashboard generator (HTML5 + Chart.js)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def generate_dashboard(report: dict[str, Any], output_path: Path) -> None:
    """Render a standalone interactive executive BI dashboard from analytical results."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    s = report["summary"]

    monthly_labels = [r["order_month"] for r in report["monthly"]] + report["forecast"]["months"]
    actual_rev = [r["revenue"] for r in report["monthly"]] + [None] * len(report["forecast"]["months"])
    actual_net = [r["net_profit"] for r in report["monthly"]] + [None] * len(report["forecast"]["months"])
    forecast_rev = [None] * (len(report["monthly"]) - 1) + [report["monthly"][-1]["revenue"]] + report["forecast"]["forecast"]

    cat_labels = [c["category_name"] for c in report["categories"]]
    cat_actual = [c["actual_margin_pct"] for c in report["categories"]]
    cat_target = [c["target_margin_pct"] for c in report["categories"]]

    reg_labels = [r["region_name"] for r in report["regions"]]
    reg_rev = [r["revenue"] for r in report["regions"]]

    abc_rows_html = "\n".join(
        f"""
        <tr>
          <td><code>{p['sku']}</code></td>
          <td>{p['product_name']}</td>
          <td>{p['category_name']}</td>
          <td class="num">{p['units_sold']:,}</td>
          <td class="num">${p['revenue']:,.2f}</td>
          <td class="num">{p['revenue_share_pct']}%</td>
          <td class="num">{p['cumulative_pct']}%</td>
          <td><span class="pill pill-{p['abc_class'].lower()}">Class {p['abc_class']}</span></td>
        </tr>
        """
        for p in report["abc_products"]
    )

    rec_items_html = "\n".join(f"<li>{rec}</li>" for rec in report["recommendations"])

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MIS Executive BI &amp; Decision Support Dashboard</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg: #0b0e14;
      --card: #111620;
      --surface: #161b22;
      --border: #21262d;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #60a5fa;
      --accent2: #818cf8;
      --green: #34d399;
      --amber: #fbbf24;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 28px;
      line-height: 1.5;
    }}
    .container {{ max-width: 1240px; margin: 0 auto; }}
    header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      border-bottom: 1px solid var(--border);
      padding-bottom: 18px;
      margin-bottom: 24px;
      flex-wrap: wrap;
      gap: 12px;
    }}
    .eyebrow {{ font-size: 11px; letter-spacing: 2.5px; color: var(--accent); text-transform: uppercase; font-weight: 600; }}
    h1 {{ font-size: 26px; font-weight: 700; margin-top: 4px; }}
    .subtitle {{ color: var(--muted); font-size: 13px; }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .kpi {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
    }}
    .kpi-label {{ font-size: 11px; letter-spacing: 1px; color: var(--muted); text-transform: uppercase; font-weight: 600; }}
    .kpi-value {{ font-size: 26px; font-weight: 700; margin: 6px 0 4px; color: #f8fafc; }}
    .kpi-sub {{ font-size: 12px; color: var(--muted); }}
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(460px, 1fr));
      gap: 20px;
      margin-bottom: 24px;
    }}
    .panel {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 24px;
    }}
    .panel h2 {{ font-size: 15px; font-weight: 600; margin-bottom: 4px; }}
    .panel p.desc {{ font-size: 12px; color: var(--muted); margin-bottom: 16px; }}
    .rec-list {{ padding-left: 18px; color: #cbd5e1; font-size: 13.5px; }}
    .rec-list li {{ margin-bottom: 8px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: 0.6px; }}
    td.num, th.num {{ text-align: right; }}
    code {{ background: var(--surface); padding: 2px 6px; border-radius: 4px; color: var(--accent); font-size: 12px; }}
    .pill {{ padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 600; }}
    .pill-a {{ background: rgba(96,165,250,0.16); color: #60a5fa; border: 1px solid rgba(96,165,250,0.35); }}
    .pill-b {{ background: rgba(129,140,248,0.16); color: #a5b4fc; border: 1px solid rgba(129,140,248,0.35); }}
    .pill-c {{ background: rgba(148,163,184,0.14); color: #94a3b8; border: 1px solid rgba(148,163,184,0.3); }}
    footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 12px; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <div class="eyebrow">Management Information Systems · Decision Support</div>
        <h1>Executive Business Intelligence Dashboard</h1>
        <div class="subtitle">SQLite 3NF Warehouse · Financial P&amp;L · ABC Pareto Classification · OLS Revenue Forecasting</div>
      </div>
      <div class="subtitle">Author: Mehmet Eren Kıvrak · FY 2026 + Q1 2027 Forecast</div>
    </header>

    <section class="kpi-grid">
      <div class="kpi">
        <div class="kpi-label">Annual Revenue</div>
        <div class="kpi-value">${s['total_revenue']:,.0f}</div>
        <div class="kpi-sub">{s['total_orders']:,} completed orders · AOV ${s['avg_order_value']:,.0f}</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Gross Profit &amp; Margin</div>
        <div class="kpi-value">${s['total_gross_profit']:,.0f}</div>
        <div class="kpi-sub">Gross Margin: {s['gross_margin_pct']}%</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Net Operating Profit</div>
        <div class="kpi-value">${s['total_net_profit']:,.0f}</div>
        <div class="kpi-sub">Net Margin: {s['net_margin_pct']}% · OpEx Ratio: {s['opex_ratio_pct']}%</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">OLS Forecast Fit (R²)</div>
        <div class="kpi-value">{report['forecast']['r_squared']:.2f}</div>
        <div class="kpi-sub">Slope: +${report['forecast']['slope']:,.0f} / month</div>
      </div>
    </section>

    <section class="panel">
      <h2>Monthly Revenue, Net Profit &amp; Q1 2027 Linear Forecast</h2>
      <p class="desc">Computed from SQLite window-function P&amp;L aggregations and Ordinary Least Squares (OLS) trend projection.</p>
      <canvas id="revChart" height="92"></canvas>
    </section>

    <div class="grid-2">
      <section class="panel" style="margin-bottom:0">
        <h2>Category Profitability vs. Target Margin (%)</h2>
        <p class="desc">Identifies margin variance across product lines for pricing governance.</p>
        <canvas id="catChart" height="175"></canvas>
      </section>
      <section class="panel" style="margin-bottom:0">
        <h2>Regional Revenue Distribution</h2>
        <p class="desc">Geographic contribution across Turkish &amp; EU (DACH) markets.</p>
        <canvas id="regChart" height="175"></canvas>
      </section>
    </div>

    <section class="panel">
      <h2>Automated Executive Decision Recommendations</h2>
      <p class="desc">Rule-based MIS insights synthesized from margin targets, ABC Pareto concentration, and OLS trend slopes.</p>
      <ul class="rec-list">{rec_items_html}</ul>
    </section>

    <section class="panel">
      <h2>ABC Pareto Product Value Classification</h2>
      <p class="desc">Class A (&lt;70% cumulative revenue), Class B (70–90%), Class C (&gt;90%).</p>
      <div style="overflow-x:auto">
        <table>
          <thead>
            <tr>
              <th>SKU</th>
              <th>Product</th>
              <th>Category</th>
              <th class="num">Units</th>
              <th class="num">Revenue</th>
              <th class="num">Share</th>
              <th class="num">Cumulative</th>
              <th>Tier</th>
            </tr>
          </thead>
          <tbody>{abc_rows_html}</tbody>
        </table>
      </div>
    </section>

    <footer>Generated by MIS Business Intelligence &amp; Decision Support Engine · github.com/mehmeteren2006-crypto/mis-bi-decision-support</footer>
  </div>

  <script>
    const gridColor = 'rgba(148, 163, 184, 0.1)';
    const tickColor = '#94a3b8';

    new Chart(document.getElementById('revChart'), {{
      type: 'line',
      data: {{
        labels: {json.dumps(monthly_labels)},
        datasets: [
          {{
            label: 'Actual Revenue ($)',
            data: {json.dumps(actual_rev)},
            borderColor: '#60a5fa',
            backgroundColor: 'rgba(96,165,250,0.12)',
            fill: true,
            tension: 0.3
          }},
          {{
            label: 'Net Profit ($)',
            data: {json.dumps(actual_net)},
            borderColor: '#34d399',
            tension: 0.3
          }},
          {{
            label: 'OLS Forecast ($)',
            data: {json.dumps(forecast_rev)},
            borderColor: '#fbbf24',
            borderDash: [6, 5],
            tension: 0.2
          }}
        ]
      }},
      options: {{
        plugins: {{ legend: {{ labels: {{ color: '#cbd5e1' }} }} }},
        scales: {{
          x: {{ ticks: {{ color: tickColor }}, grid: {{ color: gridColor }} }},
          y: {{ ticks: {{ color: tickColor }}, grid: {{ color: gridColor }} }}
        }}
      }}
    }});

    new Chart(document.getElementById('catChart'), {{
      type: 'bar',
      data: {{
        labels: {json.dumps(cat_labels)},
        datasets: [
          {{ label: 'Actual Margin %', data: {json.dumps(cat_actual)}, backgroundColor: '#60a5fa', borderRadius: 6 }},
          {{ label: 'Target Margin %', data: {json.dumps(cat_target)}, backgroundColor: '#334155', borderRadius: 6 }}
        ]
      }},
      options: {{
        plugins: {{ legend: {{ labels: {{ color: '#cbd5e1' }} }} }},
        scales: {{
          x: {{ ticks: {{ color: tickColor }}, grid: {{ display: false }} }},
          y: {{ ticks: {{ color: tickColor }}, grid: {{ color: gridColor }}, max: 100 }}
        }}
      }}
    }});

    new Chart(document.getElementById('regChart'), {{
      type: 'doughnut',
      data: {{
        labels: {json.dumps(reg_labels)},
        datasets: [{{
          data: {json.dumps(reg_rev)},
          backgroundColor: ['#60a5fa', '#818cf8', '#34d399', '#94a3b8', '#475569'],
          borderColor: '#111620',
          borderWidth: 2
        }}]
      }},
      options: {{
        plugins: {{ legend: {{ position: 'right', labels: {{ color: '#cbd5e1' }} }} }}
      }}
    }});
  </script>
</body>
</html>
"""
    output_path.write_text(html, encoding="utf-8")
