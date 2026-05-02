# 📋 Financial Statement Analysis Toolkit

An automated **balance sheet review and financial advisory tool** built with Python. Designed for use in financial advisory, due diligence and audit missions — computes key financial ratios, flags anomalies and generates a self-contained interactive HTML report.

> Author: **Yvann Ahoure** · [LinkedIn](https://www.linkedin.com/in/yvann-ahoure-a41191104) · yvannahoure@outlook.fr

---

## 🚀 Features

- **Automated ratio computation** — Liquidity (Current, Quick, Cash), Solvency (D/E, Gearing), Profitability (Gross/EBITDA/Net Margin, ROE, ROA), Working Capital
- **Anomaly detection** — Flags liquidity risks, high leverage, low profitability and earnings quality issues
- **Interactive HTML report** — KPI summary table, radar charts per company, margin trends, debt structure analysis, profitability matrix
- **Multi-company, multi-year** — Handles portfolio of companies across periods
- **Self-contained output** — Single HTML file, no server required

---

## 📁 Project Structure

```
financial-analysis-toolkit/
├── data/
│   └── financial_statements.csv    # Input: balance sheet & P&L data
├── output/
│   └── financial_analysis_report.html   # Generated report (auto-created)
├── financial_analysis.py           # Main script
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation & Usage

```bash
git clone https://github.com/yvannahoure/financial-analysis-toolkit.git
cd financial-analysis-toolkit
pip install -r requirements.txt
python financial_analysis.py
# Open output/financial_analysis_report.html in your browser
```

---

## 📋 Input Format

| Column | Type | Description |
|---|---|---|
| `Company` | string | Company name |
| `Year` | int | Fiscal year |
| `Total_Assets` | float | Total assets (€) |
| `Current_Assets` | float | Current assets (€) |
| `Revenue` | float | Total revenue (€) |
| `Net_Income` | float | Net income (€) |
| `...` | float | See data/financial_statements.csv for full schema |

---

## 🛠️ Tech Stack

| Tool | Usage |
|---|---|
| Python | Core logic |
| pandas | Data processing & ratio computation |
| Plotly | Interactive charts (radar, bar, scatter, line) |
| HTML/CSS | Report layout |

---

## 🔄 Use Cases

- **Due diligence** — Pre-acquisition financial health check
- **Audit preparation** — Analytical procedures & anomaly pre-screening
- **Advisory reporting** — Client-facing financial analysis reports
- **Portfolio monitoring** — Multi-company ratio tracking over time

---

## 📄 License

MIT
