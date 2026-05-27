-- BUSINESS QUESTION: How are our customers segmented according to the RFM model?
WITH customer_rfm AS (
    SELECT 
        c.customer_unique_id,
        MAX(o.order_purchase_timestamp) AS last_purchase_date,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(oi.price * oi.quantity) AS monetary,
        (SELECT MAX(order_purchase_timestamp) + INTERVAL '1 day' FROM orders) AS snapshot_date
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
rfm_scores AS (
    SELECT 
        customer_unique_id,
        EXTRACT(DAY FROM (snapshot_date - last_purchase_date)) AS recency,
        frequency,
        monetary,
        NTILE(5) OVER (ORDER BY EXTRACT(DAY FROM (snapshot_date - last_purchase_date)) DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM customer_rfm
)
SELECT 
    customer_unique_id,
    recency,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    CASE 
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
        WHEN r_score >= 3 AND f_score <= 3 THEN 'Potential Loyalists'
        WHEN r_score = 2 THEN 'At Risk'
        WHEN r_score = 1 AND f_score >= 2 THEN 'Lost'
        WHEN r_score = 1 AND f_score = 1 THEN 'One-Time Buyers'
        ELSE 'Other'
    END AS segment
FROM rfm_scores;
