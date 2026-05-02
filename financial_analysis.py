"""
Financial Statement Analysis Toolkit
======================================
Automated balance sheet review tool for financial advisory missions.
Computes key financial ratios, flags anomalies and produces an interactive
HTML report — designed for use in audit, due diligence and advisory contexts.

Author  : Yvann Ahoure
Contact : yvannahoure@outlook.fr
GitHub  : github.com/yvannahoure
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import os
from datetime import datetime


# ─────────────────────────────────────────────
# 1. DATA & RATIO COMPUTATION
# ─────────────────────────────────────────────

def load_and_compute(filepath: str) -> pd.DataFrame:
    """Load financial statements and compute all key ratios."""
    df = pd.read_csv(filepath)

    # ── Liquidity Ratios
    df["Current_Ratio"]     = (df["Current_Assets"] / df["Current_Liabilities"]).round(2)
    df["Quick_Ratio"]       = ((df["Current_Assets"] - df["Inventory"]) / df["Current_Liabilities"]).round(2)
    df["Cash_Ratio"]        = (df["Cash"] / df["Current_Liabilities"]).round(2)

    # ── Solvency Ratios
    df["Debt_to_Equity"]    = (df["Total_Liabilities"] / df["Equity"]).round(2)
    df["Debt_to_Assets"]    = (df["Total_Liabilities"] / df["Total_Assets"]).round(2)
    df["Gearing"]           = (df["LT_Debt"] / df["Equity"]).round(2)

    # ── Profitability Ratios
    df["Gross_Margin"]      = (df["Gross_Profit"] / df["Revenue"] * 100).round(1)
    df["EBITDA_Margin"]     = (df["EBITDA"] / df["Revenue"] * 100).round(1)
    df["Net_Margin"]        = (df["Net_Income"] / df["Revenue"] * 100).round(1)
    df["ROE"]               = (df["Net_Income"] / df["Equity"] * 100).round(1)
    df["ROA"]               = (df["Net_Income"] / df["Total_Assets"] * 100).round(1)

    # ── Working Capital & Cash
    df["Working_Capital"]   = df["Current_Assets"] - df["Current_Liabilities"]
    df["Cash_Conversion"]   = (df["Operating_CF"] / df["Net_Income"]).round(2)

    return df


def flag_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Flag financial anomalies based on advisory thresholds."""
    flags = []
    for _, row in df.iterrows():
        alerts = []
        if row["Current_Ratio"] < 1.0:
            alerts.append("⚠️ Current ratio < 1 (liquidity risk)")
        if row["Debt_to_Equity"] > 2.0:
            alerts.append("⚠️ Debt/Equity > 2 (high leverage)")
        if row["Net_Margin"] < 5:
            alerts.append("⚠️ Net margin < 5% (profitability concern)")
        if row["Cash_Conversion"] < 0.8:
            alerts.append("⚠️ Low cash conversion (quality of earnings)")
        if row["Quick_Ratio"] < 0.8:
            alerts.append("⚠️ Quick ratio < 0.8 (short-term stress)")
        flags.append(" | ".join(alerts) if alerts else "✅ No major alerts")
    df["Alerts"] = flags
    return df


# ─────────────────────────────────────────────
# 2. CHART BUILDERS
# ─────────────────────────────────────────────

BLUE  = "#1F4E79"
GREEN = "#1E8449"
RED   = "#C0392B"
AMBER = "#D4AC0D"

def chart_ratios_radar(df: pd.DataFrame, company: str) -> go.Figure:
    """Radar chart of key ratios for a given company (latest year)."""
    row = df[df["Company"] == company].sort_values("Year", ascending=False).iloc[0]

    categories = ["Current Ratio", "Quick Ratio", "Gross Margin %",
                  "EBITDA Margin %", "Net Margin %", "ROE %"]
    values = [
        min(row["Current_Ratio"] / 2, 1),
        min(row["Quick_Ratio"] / 1.5, 1),
        min(row["Gross_Margin"] / 50, 1),
        min(row["EBITDA_Margin"] / 20, 1),
        min(row["Net_Margin"] / 15, 1),
        min(row["ROE"] / 25, 1),
    ]

    fig = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor="rgba(31, 78, 121, 0.15)",
        line=dict(color=BLUE, width=2),
        name=company
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        title=f"Financial Health Radar – {company} ({int(row['Year'])})",
        margin=dict(t=60, b=40)
    )
    return fig


def chart_margin_evolution(df: pd.DataFrame) -> go.Figure:
    """Line chart: margin evolution by company over years."""
    fig = go.Figure()
    for company in df["Company"].unique():
        sub = df[df["Company"] == company].sort_values("Year")
        fig.add_trace(go.Scatter(
            x=sub["Year"].astype(str), y=sub["EBITDA_Margin"],
            mode="lines+markers", name=f"{company} – EBITDA Margin",
            line=dict(width=2), marker=dict(size=8)
        ))
    fig.update_layout(
        title="EBITDA Margin Evolution by Company (%)",
        plot_bgcolor="white",
        yaxis=dict(title="EBITDA Margin (%)", gridcolor="#ECF0F1"),
        legend=dict(orientation="h", y=-0.2),
        margin=dict(t=50, b=70)
    )
    return fig


def chart_debt_structure(df: pd.DataFrame) -> go.Figure:
    """Grouped bar: debt/equity structure comparison (latest year)."""
    latest = df.sort_values("Year", ascending=False).drop_duplicates("Company")
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Debt/Equity", x=latest["Company"],
                         y=latest["Debt_to_Equity"], marker_color=RED))
    fig.add_trace(go.Bar(name="Gearing", x=latest["Company"],
                         y=latest["Gearing"], marker_color=AMBER))
    fig.add_hline(y=1.5, line_dash="dot", line_color=BLUE,
                  annotation_text="Alert threshold (1.5x)")
    fig.update_layout(
        title="Debt Structure – Debt/Equity & Gearing (latest year)",
        barmode="group", plot_bgcolor="white",
        yaxis=dict(gridcolor="#ECF0F1"),
        margin=dict(t=50, b=40)
    )
    return fig


def chart_profitability_matrix(df: pd.DataFrame) -> go.Figure:
    """Bubble chart: ROE vs Net Margin, bubble = total assets."""
    latest = df.sort_values("Year", ascending=False).drop_duplicates("Company")
    fig = go.Figure(go.Scatter(
        x=latest["Net_Margin"], y=latest["ROE"],
        mode="markers+text",
        marker=dict(
            size=latest["Total_Assets"] / 100000,
            color=latest["EBITDA_Margin"],
            colorscale="Blues", showscale=True,
            colorbar=dict(title="EBITDA Margin %")
        ),
        text=latest["Company"],
        textposition="top center"
    ))
    fig.update_layout(
        title="Profitability Matrix – ROE vs Net Margin (bubble = total assets)",
        plot_bgcolor="white",
        xaxis=dict(title="Net Margin (%)", gridcolor="#ECF0F1"),
        yaxis=dict(title="ROE (%)", gridcolor="#ECF0F1"),
        margin=dict(t=50, b=40)
    )
    return fig


# ─────────────────────────────────────────────
# 3. HTML REPORT ASSEMBLY
# ─────────────────────────────────────────────

def build_report(df: pd.DataFrame, output_path: str) -> None:
    """Generate the full interactive HTML report."""
    generated_at = datetime.now().strftime("%d/%m/%Y %H:%M")
    latest = df.sort_values("Year", ascending=False).drop_duplicates("Company")

    # KPI summary table
    kpi_rows = ""
    for _, row in latest.iterrows():
        alert_color = "#FDEDEC" if "⚠️" in row["Alerts"] else "#EAFAF1"
        kpi_rows += f"""
        <tr style="background:{alert_color}">
          <td><strong>{row['Company']}</strong></td>
          <td>{int(row['Year'])}</td>
          <td>{row['Current_Ratio']}</td>
          <td>{row['Quick_Ratio']}</td>
          <td>{row['Debt_to_Equity']}</td>
          <td>{row['Gross_Margin']}%</td>
          <td>{row['EBITDA_Margin']}%</td>
          <td>{row['Net_Margin']}%</td>
          <td>{row['ROE']}%</td>
          <td style="font-size:9pt">{row['Alerts']}</td>
        </tr>"""

    # Radar charts for each company
    radars = ""
    for company in df["Company"].unique():
        radars += chart_ratios_radar(df, company).to_html(full_html=False, include_plotlyjs=False)

    charts = {
        "margins":  chart_margin_evolution(df).to_html(full_html=False, include_plotlyjs="cdn"),
        "debt":     chart_debt_structure(df).to_html(full_html=False, include_plotlyjs=False),
        "profit":   chart_profitability_matrix(df).to_html(full_html=False, include_plotlyjs=False),
    }

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Financial Statement Analysis – Advisory Report</title>
  <style>
    body {{ font-family: Calibri, Arial, sans-serif; background: #F4F6F9; margin: 0; color: #1A1A1A; }}
    header {{ background: #1F4E79; color: white; padding: 24px 40px; }}
    header h1 {{ font-size: 20pt; margin: 0; }}
    header p  {{ font-size: 10pt; margin: 4px 0 0; opacity: .8; }}
    .section  {{ padding: 20px 40px; }}
    h2 {{ color: #1F4E79; font-size: 13pt; border-bottom: 2px solid #1F4E79; padding-bottom: 6px; margin-bottom: 14px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 9.5pt; background: white; border-radius: 8px; overflow: hidden; }}
    th {{ background: #1F4E79; color: white; padding: 8px 10px; text-align: left; }}
    td {{ padding: 7px 10px; border-bottom: 1px solid #E8ECF0; }}
    .charts {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }}
    .charts-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }}
    .chart-box {{ background: white; border-radius: 8px; padding: 12px; border: 1px solid #D5D8DC; }}
    .chart-box.full {{ grid-column: 1/-1; }}
    footer {{ text-align: center; padding: 14px; font-size: 9pt; color: #95A5A6; background: white; border-top: 1px solid #D5D8DC; }}
  </style>
</head>
<body>
<header>
  <h1>📋 Financial Statement Analysis – Advisory Report</h1>
  <p>Generated on {generated_at} &nbsp;|&nbsp; {len(latest)} companies analysed &nbsp;|&nbsp; Author: Yvann Ahoure</p>
</header>

<div class="section">
  <h2>Key Ratios Summary &amp; Anomaly Flags</h2>
  <table>
    <tr>
      <th>Company</th><th>Year</th><th>Current R.</th><th>Quick R.</th>
      <th>D/E</th><th>Gross M.</th><th>EBITDA M.</th><th>Net M.</th>
      <th>ROE</th><th>Alerts</th>
    </tr>
    {kpi_rows}
  </table>
</div>

<div class="section">
  <h2>Margin &amp; Profitability Trends</h2>
  <div class="charts-2">
    <div class="chart-box full">{charts['margins']}</div>
    <div class="chart-box">{charts['debt']}</div>
    <div class="chart-box">{charts['profit']}</div>
  </div>
</div>

<div class="section">
  <h2>Financial Health Radar – Per Company</h2>
  <div class="charts">{radars}</div>
</div>

<footer>Financial Analysis Toolkit · Built with Python · pandas · Plotly — Yvann Ahoure · yvannahoure@outlook.fr · github.com/yvannahoure</footer>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Report generated → {output_path}")


# ─────────────────────────────────────────────
# 4. MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    DATA_PATH   = "data/financial_statements.csv"
    OUTPUT_PATH = "output/financial_analysis_report.html"
    os.makedirs("output", exist_ok=True)

    print("📂 Loading financial statements...")
    df = load_and_compute(DATA_PATH)
    df = flag_anomalies(df)

    print(f"📊 Analysed {df['Company'].nunique()} companies across {df['Year'].nunique()} years")
    print("🔍 Anomaly summary:")
    for _, row in df.sort_values("Year", ascending=False).drop_duplicates("Company").iterrows():
        print(f"   {row['Company']} ({int(row['Year'])}): {row['Alerts']}")

    print("📋 Generating report...")
    build_report(df, OUTPUT_PATH)
