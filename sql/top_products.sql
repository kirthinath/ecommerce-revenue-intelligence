-- BUSINESS QUESTION: Which are our top 10 products by revenue and what is their estimated margin?
SELECT 
    p.product_id,
    pt.product_category_name_english,
    SUM(oi.price * oi.quantity) AS total_revenue,
    SUM(oi.freight_value) AS total_freight,
    -- Estimating margin as 20% of price minus freight cost proportion (dummy logic for margin)
    SUM((oi.price * 0.20) - oi.freight_value) AS estimated_margin
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation pt ON p.product_category_name = pt.product_category_name
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.product_id, pt.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 10;
