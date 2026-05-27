-- BUSINESS QUESTION: How much potential revenue was lost due to cancelled or returned orders, broken down by category?
SELECT 
    pt.product_category_name_english AS category,
    o.order_status,
    COUNT(DISTINCT o.order_id) AS lost_orders,
    SUM(oi.price * oi.quantity) AS lost_revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation pt ON p.product_category_name = pt.product_category_name
WHERE o.order_status IN ('canceled', 'unavailable')
GROUP BY pt.product_category_name_english, o.order_status
ORDER BY lost_revenue DESC;
