-- BUSINESS QUESTION: What is the overall performance of each product category in terms of revenue, units sold, AOV, and average review score?
WITH category_metrics AS (
    SELECT 
        pt.product_category_name_english AS category,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(oi.quantity) AS total_units_sold,
        SUM(oi.price * oi.quantity) AS total_revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN product_category_name_translation pt ON p.product_category_name = pt.product_category_name
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY pt.product_category_name_english
),
category_reviews AS (
    SELECT 
        pt.product_category_name_english AS category,
        AVG(r.review_score) AS avg_review_score
    FROM order_reviews r
    JOIN orders o ON r.order_id = o.order_id
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN product_category_name_translation pt ON p.product_category_name = pt.product_category_name
    WHERE o.order_status = 'delivered'
    GROUP BY pt.product_category_name_english
)
SELECT 
    m.category,
    m.total_revenue,
    m.total_units_sold,
    m.total_orders,
    (m.total_revenue / m.total_orders) AS average_order_value,
    r.avg_review_score
FROM category_metrics m
LEFT JOIN category_reviews r ON m.category = r.category
ORDER BY m.total_revenue DESC;
