"""
E-Commerce Dataset Generator
Generates 500K+ realistic transaction records for sales analytics.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

N = 500_000

# --- Date range: 3 years ---
start_date = datetime(2021, 1, 1)
end_date = datetime(2023, 12, 31)
date_range = (end_date - start_date).days

# Seasonal weight — higher in Nov/Dec (festive), dip in Feb/Mar
def seasonal_weight(day_offset):
    date = start_date + timedelta(days=int(day_offset))
    month = date.month
    weights = {1:0.8, 2:0.7, 3:0.75, 4:0.85, 5:0.9, 6:0.85,
               7:0.9, 8:0.95, 9:1.0, 10:1.1, 11:1.4, 12:1.5}
    return weights[month]

# Weighted random dates
day_offsets = np.arange(date_range)
weights = np.array([seasonal_weight(d) for d in day_offsets])
weights /= weights.sum()
sampled_days = np.random.choice(day_offsets, size=N, p=weights)
hours = np.random.randint(0, 24, N)
minutes = np.random.randint(0, 60, N)
order_dates = [start_date + timedelta(days=int(d), hours=int(h), minutes=int(m))
               for d, h, m in zip(sampled_days, hours, minutes)]

# --- Customers ---
N_CUSTOMERS = 50_000
customer_ids = [f"CUST{str(i).zfill(6)}" for i in range(1, N_CUSTOMERS + 1)]

# Power-law distribution: few customers buy a lot
customer_probs = np.random.pareto(1.5, N_CUSTOMERS) + 1
customer_probs /= customer_probs.sum()
assigned_customers = np.random.choice(customer_ids, size=N, p=customer_probs)

# --- Products ---
categories = {
    "Electronics":     {"price_range": (500, 80000),  "margin": 0.18, "weight": 0.20},
    "Fashion":         {"price_range": (200, 8000),   "margin": 0.45, "weight": 0.25},
    "Home & Kitchen":  {"price_range": (150, 15000),  "margin": 0.30, "weight": 0.18},
    "Books":           {"price_range": (100, 2000),   "margin": 0.35, "weight": 0.10},
    "Sports":          {"price_range": (300, 20000),  "margin": 0.28, "weight": 0.12},
    "Beauty":          {"price_range": (100, 5000),   "margin": 0.55, "weight": 0.15},
}

products = []
product_id = 1
for cat, info in categories.items():
    n_products = 50
    for _ in range(n_products):
        lo, hi = info["price_range"]
        products.append({
            "product_id": f"PRD{str(product_id).zfill(5)}",
            "product_name": f"{cat} Item {product_id}",
            "category": cat,
            "base_price": round(random.uniform(lo, hi), 2),
            "margin": info["margin"],
            "weight": info["weight"]
        })
        product_id += 1

products_df = pd.DataFrame(products)
cat_weights = [categories[p["category"]]["weight"] for p in products]
cat_weights = np.array(cat_weights) / sum(cat_weights)
selected_products = np.random.choice(len(products), size=N, p=cat_weights)

# --- Order details ---
quantities = np.random.choice([1,1,1,2,2,3,4,5], size=N)

discount_pcts = np.random.choice([0, 0, 0, 5, 10, 15, 20, 25, 30], size=N)

regions = ["North", "South", "East", "West", "Central"]
region_weights = [0.22, 0.20, 0.18, 0.25, 0.15]
assigned_regions = np.random.choice(regions, size=N, p=region_weights)

channels = ["Organic", "Paid Search", "Social Media", "Email", "Direct", "Affiliate"]
channel_weights = [0.30, 0.20, 0.18, 0.12, 0.12, 0.08]
assigned_channels = np.random.choice(channels, size=N, p=channel_weights)

payment_methods = ["Credit Card", "Debit Card", "UPI", "Net Banking", "COD", "Wallet"]
pay_weights = [0.25, 0.20, 0.30, 0.08, 0.10, 0.07]
assigned_payments = np.random.choice(payment_methods, size=N, p=pay_weights)

statuses = ["Delivered", "Delivered", "Delivered", "Returned", "Cancelled", "Pending"]
stat_weights = [0.75, 0.75, 0.75, 0.08, 0.05, 0.02]
stat_weights_norm = np.array([0.75, 0.10, 0.08, 0.05, 0.02])
assigned_statuses = np.random.choice(
    ["Delivered", "Returned", "Cancelled", "Pending", "Processing"],
    size=N,
    p=stat_weights_norm
)

# Build DataFrame
prods_selected = [products[i] for i in selected_products]
base_prices = np.array([p["base_price"] for p in prods_selected])
margins = np.array([p["margin"] for p in prods_selected])

unit_prices = base_prices * (1 - discount_pcts / 100)
gross_revenue = unit_prices * quantities
cost = base_prices * (1 - margins) * quantities
net_revenue = gross_revenue
profit = net_revenue - cost

df = pd.DataFrame({
    "order_id":       [f"ORD{str(i).zfill(8)}" for i in range(1, N+1)],
    "order_date":     order_dates,
    "customer_id":    assigned_customers,
    "product_id":     [p["product_id"] for p in prods_selected],
    "product_name":   [p["product_name"] for p in prods_selected],
    "category":       [p["category"] for p in prods_selected],
    "quantity":       quantities,
    "unit_price":     unit_prices.round(2),
    "discount_pct":   discount_pcts,
    "gross_revenue":  gross_revenue.round(2),
    "cost":           cost.round(2),
    "profit":         profit.round(2),
    "region":         assigned_regions,
    "channel":        assigned_channels,
    "payment_method": assigned_payments,
    "order_status":   assigned_statuses,
})

df["order_date"] = pd.to_datetime(df["order_date"])
df["year"] = df["order_date"].dt.year
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter
df["day_of_week"] = df["order_date"].dt.day_name()

os.makedirs("data", exist_ok=True)
df.to_csv("data/ecommerce_transactions.csv", index=False)
print(f"Dataset generated: {len(df):,} rows")
print(f"Unique customers: {df['customer_id'].nunique():,}")
print(f"Date range: {df['order_date'].min().date()} to {df['order_date'].max().date()}")
print(f"Total Revenue: ₹{df['gross_revenue'].sum():,.0f}")
