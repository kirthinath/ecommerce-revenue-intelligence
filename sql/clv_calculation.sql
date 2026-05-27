-- BUSINESS QUESTION: What is the Customer Lifetime Value (CLV) for each customer?
WITH customer_orders AS (
    SELECT 
        c.customer_unique_id,
        MIN(o.order_purchase_timestamp) AS first_purchase_date,
        MAX(o.order_purchase_timestamp) AS last_purchase_date,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(oi.price * oi.quantity) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
metrics AS (
    SELECT 
        customer_unique_id,
        total_revenue,
        total_orders,
        total_revenue / total_orders AS avg_order_value,
        -- Lifespan in months; if 0, we assume 1 month for CLV calculation
        GREATEST(1, EXTRACT(epoch FROM (last_purchase_date - first_purchase_date))/2592000) AS lifespan_months
    FROM customer_orders
)
SELECT 
    customer_unique_id,
    avg_order_value,
    total_orders AS purchase_frequency,
    lifespan_months,
    (avg_order_value * total_orders * lifespan_months) AS clv
FROM metrics
ORDER BY clv DESC;
