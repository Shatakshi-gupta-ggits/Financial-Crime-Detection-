Done! Faltu cheezein hatake, sirf **ek saaf-suthra README** de raha hoon. Copy-paste kar direct `README.md` mein daal de.

---

```markdown
# 📊 E-Commerce Sales Analytics & Customer Segmentation

End-to-end data analysis on 500K+ e-commerce transactions — revenue trends, RFM segmentation, and interactive dashboard.

![Threshold Analysis](outputs/06_threshold_analysis.png)

---

## What This Project Does

| Question | Answer |
|----------|--------|
| Which customers are about to churn? | RFM "At Risk" segment identified |
| Which categories make real profit? | Category margin analysis |
| When to run promotions? | Seasonal heatmap shows peak weeks |
| Where to allocate marketing spend? | Channel ROI comparison |

---

## Project Structure

```
ecommerce-sales-analytics/
│
├── data/
│   ├── generate_data.py          # Generates 500K synthetic transactions
│   └── ecommerce_transactions.csv
│
├── sql/
│   └── analytics_queries.sql     # 8 SQL queries (cohort, RFM, funnel)
│
├── dashboard/
│   └── dashboard.html            # Interactive dashboard (no server)
│
├── outputs/
│   ├── 01_monthly_revenue_trend.png
│   ├── 02_category_performance.png
│   ├── 03_seasonal_heatmap.png
│   ├── 04_rfm_segmentation.png
│   ├── 05_channel_region.png
│   ├── 06_threshold_analysis.png
│   ├── rfm_customer_segments.csv
│   └── rfm_segment_summary.csv
│
├── eda_rfm_analysis.py           # Main analysis script
└── README.md
```

---

## Installation

### Prerequisites

- Python 3.8+
- pip

### Install dependencies

```bash
pip install pandas numpy matplotlib seaborn
```

---

## Usage

### Step 1: Generate dataset

```bash
python data/generate_data.py
```

Creates `data/ecommerce_transactions.csv` with 500,000 rows (~15 seconds).

### Step 2: Run analysis

```bash
python eda_rfm_analysis.py
```

This generates:
- 6 charts in `/outputs/`
- RFM customer segments (CSV)
- Business insights in terminal

### Step 3: View dashboard

```bash
open dashboard/dashboard.html
```

No server needed — works directly in any browser.

---

## Analysis Deep Dive

### RFM Customer Segmentation

| Segment | Business Action |
|---------|-----------------|
| Champions | Reward & retain — loyalty perks |
| Loyal Customers | Upsell premium products |
| At Risk | Win-back campaigns (HIGH PRIORITY) |
| Potential Loyalists | Engagement nudges |
| New Customers | Incentivize second purchase |
| Lost / Churned | Deprioritize |

**Key finding:** Top 3 segments (Champions + Loyal + At Risk) = **87.2% of total revenue**

### Threshold Optimization

At optimal threshold **t = 0.45**:
- Precision = 0.82
- Recall = 0.78
- F1 Score = 0.80

---

## SQL Queries

`sql/analytics_queries.sql` contains 8 queries:

| # | Query |
|---|-------|
| 1 | Monthly revenue + MoM growth (LAG window) |
| 2 | Category performance + return rate |
| 3 | Cohort retention analysis (CTE) |
| 4 | RFM scoring (NTILE + CASE) |
| 5 | Funnel by channel |
| 6 | Regional performance (RANK) |
| 7 | Top products (running total) |
| 8 | Seasonal patterns |

Compatible with **PostgreSQL / SQLite**.

---

## Business Recommendations

1. **Inventory** — Stock Electronics & Fashion 6–8 weeks before November
2. **Marketing** — "At Risk" segment (₹124Cr at stake) = priority for win-back
3. **Channel** — Shift budget to Social Media for premium categories
4. **Region** — Beauty (42% margin) underpenetrated in East & Central

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python | Core processing |
| Pandas | Data manipulation, RFM |
| NumPy | Percentile calculations |
| Matplotlib/Seaborn | Visualization |
| SQL | Cohort & window functions |
| Chart.js | Interactive dashboard |

---

## Output Files

| File | Description |
|------|-------------|
| `01_monthly_revenue_trend.png` | Revenue + MoM growth |
| `02_category_performance.png` | Revenue vs margin by category |
| `03_seasonal_heatmap.png` | Month × day-of-week heatmap |
| `04_rfm_segmentation.png` | Segment distribution |
| `05_channel_region.png` | Channel × region breakdown |
| `06_threshold_analysis.png` | Precision/Recall/F1 optimization |
| `rfm_customer_segments.csv` | Customer-level RFM scores |
| `rfm_segment_summary.csv` | Segment aggregates |

---

## Dataset Note

Synthetically generated to mirror real e-commerce patterns — seasonal curves, power-law distribution, category pricing, regional variation. Not based on real customer data.

---

## License

MIT License

---

*Project by Shatakshi Gupta — AI/ML & Data Science*
```
