-- ============================================================
-- E-Commerce Sales Analytics — SQL Query Bank
-- Author: Shatakshi Gupta
-- Description: Core analytical queries used in this project
-- ============================================================


-- ============================================================
-- 1. REVENUE TRENDS — Monthly Revenue & Growth Rate
-- ============================================================
SELECT
    year,
    month,
    COUNT(DISTINCT order_id)                          AS total_orders,
    COUNT(DISTINCT customer_id)                       AS unique_customers,
    ROUND(SUM(gross_revenue), 2)                      AS total_revenue,
    ROUND(SUM(profit), 2)                             AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(gross_revenue), 0) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(gross_revenue), 2)                      AS avg_order_value,
    LAG(SUM(gross_revenue)) OVER (ORDER BY year, month) AS prev_month_revenue,
    ROUND(
        (SUM(gross_revenue) - LAG(SUM(gross_revenue)) OVER (ORDER BY year, month))
        / NULLIF(LAG(SUM(gross_revenue)) OVER (ORDER BY year, month), 0) * 100, 2
    )                                                 AS mom_growth_pct
FROM transactions
WHERE order_status = 'Delivered'
GROUP BY year, month
ORDER BY year, month;


-- ============================================================
-- 2. CATEGORY PERFORMANCE — Revenue, Profit, Return Rate
-- ============================================================
SELECT
    category,
    COUNT(DISTINCT order_id)                                   AS total_orders,
    ROUND(SUM(gross_revenue), 2)                               AS total_revenue,
    ROUND(SUM(profit), 2)                                      AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(gross_revenue), 0) * 100, 2) AS margin_pct,
    ROUND(AVG(unit_price), 2)                                  AS avg_unit_price,
    SUM(CASE WHEN order_status = 'Returned' THEN 1 ELSE 0 END) AS returns,
    ROUND(
        SUM(CASE WHEN order_status = 'Returned' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                          AS return_rate_pct
FROM transactions
GROUP BY category
ORDER BY total_revenue DESC;


-- ============================================================
-- 3. COHORT ANALYSIS — Monthly Customer Retention
-- ============================================================
WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM transactions
    GROUP BY customer_id
),
customer_activity AS (
    SELECT
        t.customer_id,
        DATE_TRUNC('month', t.order_date)    AS activity_month,
        fp.cohort_month
    FROM transactions t
    JOIN first_purchase fp ON t.customer_id = fp.customer_id
),
cohort_data AS (
    SELECT
        cohort_month,
        activity_month,
        COUNT(DISTINCT customer_id) AS active_customers,
        EXTRACT(MONTH FROM AGE(activity_month, cohort_month)) AS months_since_first
    FROM customer_activity
    GROUP BY cohort_month, activity_month
),
cohort_size AS (
    SELECT cohort_month, active_customers AS cohort_customers
    FROM cohort_data
    WHERE months_since_first = 0
)
SELECT
    cd.cohort_month,
    cd.months_since_first,
    cd.active_customers,
    cs.cohort_customers,
    ROUND(cd.active_customers * 100.0 / cs.cohort_customers, 2) AS retention_rate_pct
FROM cohort_data cd
JOIN cohort_size cs ON cd.cohort_month = cs.cohort_month
ORDER BY cd.cohort_month, cd.months_since_first;


-- ============================================================
-- 4. RFM SCORING — Per Customer
-- ============================================================
WITH rfm_base AS (
    SELECT
        customer_id,
        MAX(order_date)                                AS last_order_date,
        DATEDIFF('2024-01-01', MAX(order_date))        AS recency_days,
        COUNT(DISTINCT order_id)                       AS frequency,
        ROUND(SUM(gross_revenue), 2)                   AS monetary
    FROM transactions
    WHERE order_status = 'Delivered'
    GROUP BY customer_id
),
rfm_scored AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency_days ASC)  AS R,   -- lower days = better
        NTILE(5) OVER (ORDER BY frequency DESC)    AS F,
        NTILE(5) OVER (ORDER BY monetary DESC)     AS M
    FROM rfm_base
)
SELECT *,
    CONCAT(R, F, M) AS rfm_score,
    CASE
        WHEN R >= 4 AND F >= 4 AND M >= 4 THEN 'Champions'
        WHEN R >= 3 AND F >= 3             THEN 'Loyal Customers'
        WHEN R >= 4 AND F <= 2             THEN 'New Customers'
        WHEN R <= 2 AND F >= 3             THEN 'At Risk'
        WHEN R = 1 AND F = 1               THEN 'Lost/Churned'
        ELSE 'Potential Loyalists'
    END AS customer_segment
FROM rfm_scored;


-- ============================================================
-- 5. FUNNEL METRICS — Channel Conversion & Revenue
-- ============================================================
SELECT
    channel,
    COUNT(DISTINCT customer_id)                                 AS total_customers,
    COUNT(DISTINCT order_id)                                    AS total_orders,
    ROUND(SUM(gross_revenue), 2)                                AS total_revenue,
    ROUND(AVG(gross_revenue), 2)                                AS avg_order_value,
    SUM(CASE WHEN order_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    ROUND(
        SUM(CASE WHEN order_status = 'Delivered' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                           AS delivery_rate_pct
FROM transactions
GROUP BY channel
ORDER BY total_revenue DESC;


-- ============================================================
-- 6. REGIONAL PERFORMANCE — Revenue & AOV by Region
-- ============================================================
SELECT
    region,
    year,
    COUNT(DISTINCT order_id)   AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(gross_revenue), 2) AS revenue,
    ROUND(AVG(gross_revenue), 2) AS aov,
    ROUND(SUM(profit), 2)        AS profit,
    RANK() OVER (PARTITION BY year ORDER BY SUM(gross_revenue) DESC) AS revenue_rank
FROM transactions
WHERE order_status = 'Delivered'
GROUP BY region, year
ORDER BY year, revenue_rank;


-- ============================================================
-- 7. TOP PRODUCTS — By Revenue (with running total)
-- ============================================================
SELECT
    product_id,
    product_name,
    category,
    COUNT(DISTINCT order_id)     AS total_orders,
    SUM(quantity)                AS units_sold,
    ROUND(SUM(gross_revenue), 2) AS total_revenue,
    ROUND(AVG(unit_price), 2)    AS avg_selling_price,
    ROUND(SUM(profit), 2)        AS total_profit,
    ROUND(
        SUM(gross_revenue) * 100.0
        / SUM(SUM(gross_revenue)) OVER (), 2
    )                            AS revenue_share_pct,
    SUM(SUM(gross_revenue)) OVER (
        ORDER BY SUM(gross_revenue) DESC
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    )                            AS running_total_revenue
FROM transactions
WHERE order_status = 'Delivered'
GROUP BY product_id, product_name, category
ORDER BY total_revenue DESC
LIMIT 20;


-- ============================================================
-- 8. SEASONAL PATTERNS — Quarter & Day-of-Week Analysis
-- ============================================================
SELECT
    quarter,
    day_of_week,
    COUNT(DISTINCT order_id)     AS orders,
    ROUND(SUM(gross_revenue), 2) AS revenue,
    ROUND(AVG(gross_revenue), 2) AS aov
FROM transactions
WHERE order_status = 'Delivered'
GROUP BY quarter, day_of_week
ORDER BY quarter,
    CASE day_of_week
        WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2
        WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4
        WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6
        WHEN 'Sunday' THEN 7
    END;
