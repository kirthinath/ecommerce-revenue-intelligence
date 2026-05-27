-- BUSINESS QUESTION: What is our customer retention rate by monthly cohort over time?
WITH first_purchases AS (
    SELECT 
        c.customer_unique_id,
        DATE_TRUNC('month', MIN(o.order_purchase_timestamp)) AS cohort_month
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
customer_activities AS (
    SELECT 
        fp.customer_unique_id,
        fp.cohort_month,
        DATE_TRUNC('month', o.order_purchase_timestamp) AS activity_month,
        EXTRACT(year FROM age(DATE_TRUNC('month', o.order_purchase_timestamp), fp.cohort_month)) * 12 + 
        EXTRACT(month FROM age(DATE_TRUNC('month', o.order_purchase_timestamp), fp.cohort_month)) AS cohort_index
    FROM first_purchases fp
    JOIN customers c ON fp.customer_unique_id = c.customer_unique_id
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
),
cohort_sizes AS (
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_unique_id) AS total_customers
    FROM first_purchases
    GROUP BY cohort_month
),
retention_counts AS (
    SELECT 
        cohort_month,
        cohort_index,
        COUNT(DISTINCT customer_unique_id) AS retained_customers
    FROM customer_activities
    GROUP BY cohort_month, cohort_index
)
SELECT 
    r.cohort_month,
    s.total_customers,
    r.cohort_index,
    r.retained_customers,
    (r.retained_customers::FLOAT / s.total_customers) * 100 AS retention_rate_percentage
FROM retention_counts r
JOIN cohort_sizes s ON r.cohort_month = s.cohort_month
ORDER BY r.cohort_month, r.cohort_index;
