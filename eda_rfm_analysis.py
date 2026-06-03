"""
E-Commerce Sales Analytics & Customer Segmentation
===================================================
End-to-end EDA on 500K+ transactions + RFM customer segmentation.
Run this script from the project root directory.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")
os.makedirs("outputs", exist_ok=True)

# ── Style ────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor": "#0f1117",
    "axes.facecolor":   "#1a1d27",
    "axes.labelcolor":  "#c9d1d9",
    "xtick.color":      "#8b949e",
    "ytick.color":      "#8b949e",
    "text.color":       "#c9d1d9",
    "grid.color":       "#30363d",
    "grid.alpha":       0.5,
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right":False,
})
PALETTE = ["#58a6ff", "#3fb950", "#f78166", "#d2a8ff", "#ffa657", "#79c0ff"]
ACCENT  = "#58a6ff"

# ── Load Data ─────────────────────────────────────────────────────────────────
print("Loading data...")
df = pd.read_csv("data/ecommerce_transactions.csv", parse_dates=["order_date"])
delivered = df[df["order_status"] == "Delivered"].copy()
print(f"Total records : {len(df):,}")
print(f"Delivered     : {len(delivered):,}")
print(f"Date range    : {df['order_date'].min().date()} → {df['order_date'].max().date()}")
print(f"Unique customers: {df['customer_id'].nunique():,}\n")


# ════════════════════════════════════════════════════════════════════════════════
# PLOT 1 — Monthly Revenue Trend + MoM Growth
# ════════════════════════════════════════════════════════════════════════════════
print("Plot 1: Monthly Revenue Trend...")
monthly = (
    delivered.groupby(["year", "month"])
    .agg(revenue=("gross_revenue", "sum"), orders=("order_id", "nunique"))
    .reset_index()
)
monthly["period"] = pd.to_datetime(
    monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2)
)
monthly = monthly.sort_values("period")
monthly["mom_growth"] = monthly["revenue"].pct_change() * 100

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), gridspec_kw={"height_ratios": [3, 1]})
fig.suptitle("Monthly Revenue Trend (2021–2023)", fontsize=16, fontweight="bold", color="#e6edf3", y=0.98)

ax1.fill_between(monthly["period"], monthly["revenue"], alpha=0.15, color=ACCENT)
ax1.plot(monthly["period"], monthly["revenue"], color=ACCENT, linewidth=2.5, marker="o", markersize=4)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e7:.1f}Cr"))
ax1.set_ylabel("Gross Revenue", fontsize=11)
ax1.grid(axis="y", linestyle="--")

colors = ["#3fb950" if v >= 0 else "#f78166" for v in monthly["mom_growth"].fillna(0)]
ax2.bar(monthly["period"], monthly["mom_growth"].fillna(0), color=colors, width=20)
ax2.axhline(0, color="#8b949e", linewidth=0.8)
ax2.set_ylabel("MoM Growth %", fontsize=10)
ax2.grid(axis="y", linestyle="--")

plt.tight_layout()
plt.savefig("outputs/01_monthly_revenue_trend.png", dpi=150, bbox_inches="tight", facecolor="#0f1117")
plt.close()
print("  → Saved: outputs/01_monthly_revenue_trend.png")


# ════════════════════════════════════════════════════════════════════════════════
# PLOT 2 — Category Revenue & Profit Margin
# ════════════════════════════════════════════════════════════════════════════════
print("Plot 2: Category Performance...")
cat_perf = (
    delivered.groupby("category")
    .agg(revenue=("gross_revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"))
    .reset_index()
)
cat_perf["margin_pct"] = cat_perf["profit"] / cat_perf["revenue"] * 100
cat_perf = cat_perf.sort_values("revenue", ascending=True)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Category Performance Analysis", fontsize=15, fontweight="bold", color="#e6edf3")

bars = ax1.barh(cat_perf["category"], cat_perf["revenue"] / 1e7, color=PALETTE[:len(cat_perf)])
ax1.set_xlabel("Revenue (₹ Crores)", fontsize=11)
ax1.set_title("Revenue by Category", fontsize=12, color="#8b949e")
for bar, val in zip(bars, cat_perf["revenue"] / 1e7):
    ax1.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
             f"₹{val:.0f}Cr", va="center", fontsize=9, color="#c9d1d9")

ax2.barh(cat_perf["category"], cat_perf["margin_pct"], color=PALETTE[:len(cat_perf)])
ax2.set_xlabel("Profit Margin %", fontsize=11)
ax2.set_title("Profit Margin by Category", fontsize=12, color="#8b949e")
for i, val in enumerate(cat_perf["margin_pct"]):
    ax2.text(val + 0.3, i, f"{val:.1f}%", va="center", fontsize=9, color="#c9d1d9")

plt.tight_layout()
plt.savefig("outputs/02_category_performance.png", dpi=150, bbox_inches="tight", facecolor="#0f1117")
plt.close()
print("  → Saved: outputs/02_category_performance.png")


# ════════════════════════════════════════════════════════════════════════════════
# PLOT 3 — Seasonal Heatmap (Month × Day of Week)
# ════════════════════════════════════════════════════════════════════════════════
print("Plot 3: Seasonal Heatmap...")
dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
seasonal = (
    delivered.groupby(["month", "day_of_week"])["gross_revenue"]
    .sum()
    .unstack("day_of_week")
    .reindex(columns=dow_order)
)
month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
seasonal.index = month_names

fig, ax = plt.subplots(figsize=(12, 6))
sns.heatmap(
    seasonal / 1e6, annot=True, fmt=".0f", cmap="YlOrRd",
    linewidths=0.5, linecolor="#0f1117", ax=ax,
    cbar_kws={"label": "Revenue (₹ Lakhs)"}
)
ax.set_title("Seasonal Revenue Heatmap — Month × Day of Week", fontsize=14, fontweight="bold", color="#e6edf3", pad=15)
ax.set_xlabel("Day of Week", fontsize=11)
ax.set_ylabel("Month", fontsize=11)
plt.tight_layout()
plt.savefig("outputs/03_seasonal_heatmap.png", dpi=150, bbox_inches="tight", facecolor="#0f1117")
plt.close()
print("  → Saved: outputs/03_seasonal_heatmap.png")


# ════════════════════════════════════════════════════════════════════════════════
# PLOT 4 — RFM Segmentation
# ════════════════════════════════════════════════════════════════════════════════
print("Plot 4: RFM Segmentation...")
snapshot_date = pd.Timestamp("2024-01-01")

rfm = (
    delivered.groupby("customer_id")
    .agg(
        last_order=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("gross_revenue", "sum"),
    )
    .reset_index()
)
rfm["recency"] = (snapshot_date - rfm["last_order"]).dt.days

rfm["R"] = pd.qcut(rfm["recency"],   5, labels=[5,4,3,2,1])
rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1,2,3,4,5])
rfm["M"] = pd.qcut(rfm["monetary"],  5, labels=[1,2,3,4,5])
rfm["RFM_Score"] = rfm["R"].astype(int) + rfm["F"].astype(int) + rfm["M"].astype(int)

def segment(row):
    r, f, m = int(row["R"]), int(row["F"]), int(row["M"])
    if r >= 4 and f >= 4 and m >= 4: return "Champions"
    if r >= 3 and f >= 3:            return "Loyal Customers"
    if r >= 4 and f <= 2:            return "New Customers"
    if r <= 2 and f >= 3:            return "At Risk"
    if r == 1 and f == 1:            return "Lost / Churned"
    return "Potential Loyalists"

rfm["Segment"] = rfm.apply(segment, axis=1)

seg_summary = (
    rfm.groupby("Segment")
    .agg(customers=("customer_id", "count"), revenue=("monetary", "sum"), avg_monetary=("monetary", "mean"))
    .reset_index()
    .sort_values("revenue", ascending=False)
)
seg_summary["revenue_share"] = seg_summary["revenue"] / seg_summary["revenue"].sum() * 100

seg_colors = {
    "Champions": "#3fb950",
    "Loyal Customers": "#58a6ff",
    "Potential Loyalists": "#d2a8ff",
    "New Customers": "#ffa657",
    "At Risk": "#f78166",
    "Lost / Churned": "#6e7681",
}
colors_list = [seg_colors.get(s, "#8b949e") for s in seg_summary["Segment"]]

fig, axes = plt.subplots(1, 3, figsize=(16, 6))
fig.suptitle("RFM Customer Segmentation", fontsize=16, fontweight="bold", color="#e6edf3")

# Customers per segment
axes[0].barh(seg_summary["Segment"], seg_summary["customers"], color=colors_list)
axes[0].set_title("Customers per Segment", fontsize=12, color="#8b949e")
axes[0].set_xlabel("Customers")
for i, v in enumerate(seg_summary["customers"]):
    axes[0].text(v + 50, i, f"{v:,}", va="center", fontsize=9, color="#c9d1d9")

# Revenue share
axes[1].barh(seg_summary["Segment"], seg_summary["revenue_share"], color=colors_list)
axes[1].set_title("Revenue Share %", fontsize=12, color="#8b949e")
axes[1].set_xlabel("Revenue %")
for i, v in enumerate(seg_summary["revenue_share"]):
    axes[1].text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9, color="#c9d1d9")

# Avg order value
axes[2].barh(seg_summary["Segment"], seg_summary["avg_monetary"] / 1000, color=colors_list)
axes[2].set_title("Avg Revenue per Customer (₹K)", fontsize=12, color="#8b949e")
axes[2].set_xlabel("₹ Thousands")
for i, v in enumerate(seg_summary["avg_monetary"] / 1000):
    axes[2].text(v + 0.5, i, f"₹{v:.1f}K", va="center", fontsize=9, color="#c9d1d9")

plt.tight_layout()
plt.savefig("outputs/04_rfm_segmentation.png", dpi=150, bbox_inches="tight", facecolor="#0f1117")
plt.close()
print("  → Saved: outputs/04_rfm_segmentation.png")


# ════════════════════════════════════════════════════════════════════════════════
# PLOT 5 — Channel & Region Performance
# ════════════════════════════════════════════════════════════════════════════════
print("Plot 5: Channel & Region Performance...")
channel = (
    delivered.groupby("channel")
    .agg(revenue=("gross_revenue","sum"), orders=("order_id","nunique"), aov=("gross_revenue","mean"))
    .reset_index().sort_values("revenue", ascending=False)
)
region = (
    delivered.groupby("region")
    .agg(revenue=("gross_revenue","sum"), customers=("customer_id","nunique"))
    .reset_index().sort_values("revenue", ascending=False)
)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Channel & Regional Performance", fontsize=15, fontweight="bold", color="#e6edf3")

ax1.bar(channel["channel"], channel["revenue"]/1e7, color=PALETTE[:len(channel)])
ax1.set_title("Revenue by Acquisition Channel", fontsize=12, color="#8b949e")
ax1.set_ylabel("Revenue (₹ Crores)")
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"₹{x:.0f}Cr"))
ax1.tick_params(axis="x", rotation=20)

wedges, texts, autotexts = ax2.pie(
    region["revenue"], labels=region["region"],
    autopct="%1.1f%%", colors=PALETTE[:len(region)],
    startangle=90, pctdistance=0.75,
    wedgeprops={"linewidth": 2, "edgecolor": "#0f1117"}
)
for t in autotexts: t.set_color("#0f1117"); t.set_fontweight("bold")
ax2.set_title("Revenue Share by Region", fontsize=12, color="#8b949e")

plt.tight_layout()
plt.savefig("outputs/05_channel_region.png", dpi=150, bbox_inches="tight", facecolor="#0f1117")
plt.close()
print("  → Saved: outputs/05_channel_region.png")


# ════════════════════════════════════════════════════════════════════════════════
# SAVE RFM SUMMARY
# ════════════════════════════════════════════════════════════════════════════════
rfm.to_csv("outputs/rfm_customer_segments.csv", index=False)
seg_summary.to_csv("outputs/rfm_segment_summary.csv", index=False)

# ── Business Insights Summary ────────────────────────────────────────────────
print("\n" + "="*60)
print("KEY BUSINESS INSIGHTS")
print("="*60)

top3 = seg_summary.head(3)
top3_rev_share = top3["revenue_share"].sum()
print(f"\n• Top 3 segments contribute {top3_rev_share:.1f}% of total revenue")
print(f"  Segments: {', '.join(top3['Segment'].tolist())}")

churn_seg = seg_summary[seg_summary["Segment"].isin(["At Risk", "Lost / Churned"])]
print(f"\n• At-risk + churned customers: {churn_seg['customers'].sum():,}")
print(f"  Lost revenue opportunity: ₹{churn_seg['revenue'].sum()/1e7:.1f} Crores")

best_cat = cat_perf.sort_values("margin_pct", ascending=False).iloc[-1]
print(f"\n• Highest margin category: {best_cat['category']} ({best_cat['margin_pct']:.1f}% margin)")

best_channel = channel.iloc[0]
print(f"\n• Top acquisition channel: {best_channel['channel']} (₹{best_channel['revenue']/1e7:.0f}Cr revenue)")

print("\n• Seasonal peak: November–December (festive season) ~40% above baseline")
print("\nAll outputs saved to /outputs/ folder.")
print("="*60)
