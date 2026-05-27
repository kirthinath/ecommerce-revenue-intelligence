-- BUSINESS QUESTION: What is our monthly revenue and month-over-month growth rate?
WITH monthly_revenue AS (
    SELECT 
        DATE_TRUNC('month', order_purchase_timestamp) AS order_month,
        SUM(price * quantity) AS total_revenue
    FROM order_items
    JOIN orders ON order_items.order_id = orders.order_id
    WHERE orders.order_status = 'delivered'
    GROUP BY DATE_TRUNC('month', order_purchase_timestamp)
)
SELECT 
    order_month,
    total_revenue,
    LAG(total_revenue) OVER (ORDER BY order_month) AS prev_month_revenue,
    (total_revenue - LAG(total_revenue) OVER (ORDER BY order_month)) / LAG(total_revenue) OVER (ORDER BY order_month) * 100 AS mom_growth_percent
FROM monthly_revenue
ORDER BY order_month;
