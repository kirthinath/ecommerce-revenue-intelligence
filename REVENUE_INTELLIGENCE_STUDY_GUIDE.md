# E-Commerce Revenue Intelligence Platform: Complete Study & Interview Guide

This document is your definitive guide to understanding, explaining, and defending the End-to-End E-Commerce Revenue Intelligence Platform you built. It covers everything from raw data ingestion to final business insights, with exact numbers and business applications.

---

## 1. PROJECT STORY
**The Problem:** E-commerce businesses generate massive amounts of data across scattered systems—orders, payments, reviews, and products are often siloed. Without joining this data, leadership cannot identify which categories drive profit, which customers are at risk of churning, or where revenue is leaking in the fulfillment process.

**The Solution:** I built an End-to-End Revenue Intelligence Platform using the Olist Brazilian E-Commerce dataset. It ingests 8 disjointed raw CSV tables (over 100k+ orders), cleans and merges them into a single analytical master table, and powers a Plotly Dash dashboard and a comprehensive set of SQL business queries.

**The Data Flow:**
1. **Raw Data:** 8 separate CSVs (Orders, Items, Customers, Products, Payments, Reviews, Sellers, Translations).
2. **Processing (`cleaning.py`):** Aggregates line items, handles duplicates, merges the tables via Left Joins, and engineers features like `delivery_days` and `revenue`. Output: `cleaned_master.csv`.
3. **Analytics (`metrics.py` & `rfm.py`):** Calculates business KPIs (AOV, CLV, Cohort Retention) and scores every customer via the RFM (Recency, Frequency, Monetary) model.
4. **Insights & Dashboards:** SQL scripts answer ad-hoc executive questions, and a Dash app visualizes KPIs (e.g., +18.2% Revenue growth, AOV of ~$137).

**Who Uses It:** 
- **CEO/Executives:** For tracking high-level KPIs and YoY growth.
- **Marketing Teams:** For targeting 'At Risk' vs. 'Champion' customers identified by the RFM model.
- **Operations Teams:** For identifying revenue leaks (e.g., the 3.0% cancellation rate costing ~$396k) and late deliveries (8.0%).

---

## 2. DATA CLEANING
*Located in `cleaning.py`*

1. **Removing Duplicates in Orders:** Dropped duplicates subsetting by `order_id`. *Why:* Essential to prevent double-counting revenue.
2. **Aggregating `order_items`:** Grouped by `order_id`, `product_id`, and `seller_id`. Counted `order_item_id` as quantity, summed `freight_value`, and took the `max` price. *Why:* The raw data had one row per item unit. Aggregating calculates the true quantity.
3. **Calculating Revenue:** Created a new column: `revenue = price * quantity`. *Why:* This is the core metric for all financial reporting.
4. **Dominant Payment Type:** Sorted by `payment_value` descending, grouped by `order_id`, and took the `.first()`. *Why:* An order might have a voucher and a credit card. We want the primary payment method for analysis.
5. **Merging (The Schema Build):** Used sequential `LEFT JOIN` operations starting from the aggregated items table, joining orders, customers, products, translations, payments, reviews, and sellers. *Why:* Creates a denormalized master table for fast querying and analysis.
6. **Handling Missing Values:** Filled missing `product_category_name_english` with 'unknown'. Dropped rows where `order_approved_at` or `order_delivered_customer_date` were null. *Why:* If an order has no delivery date, it never completed the revenue cycle, so it must be excluded from post-purchase analysis.
7. **Fixing Dtypes & Engineering Dates:** Converted date strings to `datetime` objects. Extracted `order_month`, `order_year`. Engineered `delivery_days` (delivered date minus purchase date) and `is_late_delivery` (1 if delivered > estimated). *Why:* Enables time-series analysis and operational KPI tracking.

---

## 3. BUSINESS METRICS
*Located in `metrics.py`*

1. **Total Revenue & Total Orders:** The raw sum of the `revenue` column and unique count of `order_id`. *CEO view: The ultimate north star.*
2. **Average Order Value (AOV):** `Total Revenue / Total Orders`. Our AOV is ~$137. *Why it matters: Increasing AOV is the cheapest way to grow revenue without increasing Customer Acquisition Cost (CAC).*
3. **Purchase Frequency:** `Total Orders / Total Customers`. *Why it matters: Tells us how often users buy.*
4. **Cohort Retention Rate:** Calculated by finding the customer's first purchase month, calculating the months since first purchase (cohort index), and plotting a heatmap. *Why it matters: Shows if we are retaining users over time. A CEO looks at this to judge product-market fit.*
5. **Customer Churn Rate:** `1 - Average Retention Rate`. 
6. **Customer Lifespan:** `1 / Churn Rate` (in months).
7. **Customer Lifetime Value (CLV):** `AOV * Purchase Frequency * Customer Lifespan`. *Why it matters: Defines exactly how much we can afford to spend on CAC.*

---

## 4. RFM ANALYSIS
*Located in `rfm.py`*

RFM scores customers from 1 (worst) to 5 (best) using Quintiles (`pd.qcut`).
- **Recency (R):** Days since last purchase. Lower days = higher score.
- **Frequency (F):** Distinct orders. Higher count = higher score.
- **Monetary (M):** Total revenue from customer. Higher sum = higher score.

**Segments Created:**
1. **Champions (R>=4, F>=4, M>=4):** 6,517 customers driving 13.5% ($1.78M) of revenue. *Action:* VIP loyalty tier, early access.
2. **Loyal (R>=3, F>=3):** Strong repeat buyers. *Action:* Upsell/cross-sell campaigns.
3. **New Customers (R>=4, F<=2):** Bought recently but infrequently. *Action:* Onboarding campaigns, 2nd-purchase discounts.
4. **Potential Loyalists (R>=3, F<=3):** Average recency and frequency. *Action:* Recommend related products.
5. **At Risk (R=2):** 18,576 customers. Historic value: $2.68M. Haven't bought in a while. *Action:* "We Miss You" win-back campaigns.
6. **Lost (R=1, F>=2):** Used to buy often, haven't returned. *Action:* Aggressive discounts.
7. **One-Time Buyers (R=1, F=1):** The largest segment. Bought once long ago. *Action:* Retargeting ads if CAC allows.

---

## 5. SQL QUERIES
*Located in `sql/`*

1. **`category_performance.sql`:** Aggregates revenue, units sold, and AOV by category, joined with average review score. *Action: Allocate marketing budget to high-revenue, high-review categories.*
2. **`clv_calculation.sql`:** Calculates AOV, lifespan, and CLV at the customer level using `epoch` time differences. *Action: Identify highest CLV users for lookalike audience targeting.*
3. **`cohort_retention.sql`:** Uses `DATE_TRUNC` and `age()` to build cohort indices, calculating retention percentage over time. *Action: Diagnose if product updates hurt or helped retention.*
4. **`revenue_by_month.sql`:** Uses window functions (`LAG()`) to calculate MoM growth percent. *Action: Financial planning and seasonal forecasting.*
5. **`revenue_leakage.sql`:** Sums revenue where order status is 'canceled' or 'unavailable'. Found $396k in leakage. *Action: Fix supplier inventory syncing.*
6. **`top_products.sql`:** Identifies top 10 products and calculates an estimated margin (20% of price minus freight). *Action: Optimize supply chain for these specific SKUs.*

---

## 6. DASHBOARD EXPLANATION
*Located in `dashboard/pages/executive_summary.py` (Plotly Dash)*

1. **KPI Cards:** Show Revenue (+18.2%), AOV (+5.1%), Customers, and Retention. *Why: Gives the CEO a 5-second pulse check on the business.*
2. **Monthly Revenue Trend (Line Chart):** Plotted with a filled area below the line. *Why: Highlights the massive 71.8% spike in November (Black Friday), indicating heavy seasonality.*
3. **Top 5 Categories by Revenue (Donut Chart):** Shows market share of top sellers. *Why a donut? It visually represents composition and parts-of-a-whole much better than a bar chart when limited to 5 categories, answering "What drives our core business?"*

---

## 7. BUSINESS INSIGHTS
*From `insights_report.md`*

1. **Underperforming Categories:** `security_and_services` generated only $283. *Action:* Audit catalog, consider phasing out.
2. **High-Value Concentration:** Champions are 6,517 users driving $1.78M. *Action:* VIP loyalty tier.
3. **Revenue Leakage:** 3.0% of orders lost to cancellations/unavailable stock ($396k). *Action:* Real-time inventory syncing.
4. **Late Deliveries:** 8.0% late delivery rate costing $105k in CLV. *Action:* Buffer delivery estimates by 2 days.
5. **Geographic Concentration:** SP state is 38.3% of revenue. *Action:* Geo-fenced marketing in secondary states (MG, RS).
6. **Voucher Underutilization:** Only 2.1% of revenue uses vouchers. *Action:* Automated milestone vouchers.
7. **Seasonal Spikes:** November is 71.8% higher than average. *Action:* Pre-negotiate Q4 freight rates in Q2.
8. **Churn Prevention:** 18,576 'At Risk' customers ($2.68M value). *Action:* "We Miss You" 15% discount email sequence.
9. **Cross-Sell:** Avg order is 1.04 items. *Action:* "Frequently Bought Together" widget to boost AOV by 10%.
10. **Payment Friction:** Boleto (cash) is 17.6% of revenue, causing drop-offs. *Action:* Push PIX instant payments.

---

## 8. HOW TO EXPLAIN THIS PROJECT

**30-Second Elevator Pitch**
"I built an end-to-end revenue intelligence platform using Python and SQL that ingested over 100,000 e-commerce orders. I engineered an automated data pipeline, segmented customers using an RFM model, and built a dashboard that uncovered $396,000 in revenue leakage due to inventory issues and identified a $2.6M opportunity in reactivating 'At Risk' customers."

**1-Minute Version**
"In my recent project, I acted as a full-stack data analyst for an e-commerce dataset of 100k+ orders. I used Pandas to clean and merge 8 separate databases into a unified schema, handling missing delivery dates and aggregating line items. Then, I wrote complex SQL queries using Window Functions to calculate Cohort Retention and Month-over-Month growth. I implemented an RFM algorithm in Python to segment customers, finding that our 'Champions' generated 13.5% of revenue despite being a small fraction of the base. Finally, I visualized this in a Plotly Dash dashboard, providing actionable recommendations to reduce our 8% late delivery rate and increase cross-selling."

**Technical Version (For Tech Interviews)**
"I built a data pipeline processing relational e-commerce data. The raw data was normalized across 8 CSVs. I used Pandas to handle duplicate `order_id`s, aggregate item quantities grouped by product and seller, and execute left joins to build a denormalized master table. I engineered features like `delivery_days`. For analytics, I wrote SQL using CTEs and Window Functions (`LAG` for MoM growth, `NTILE(5)` for RFM scoring, and `DATE_TRUNC` for cohort analysis). The frontend is a Plotly Dash application with callback functions taking inputs for year, category, and segment to dynamically update plotly express charts."

**Business Version (For Stakeholder Interviews)**
"This project was about finding hidden revenue. I audited the entire customer lifecycle. I found that we were losing nearly $400k to canceled orders because of poor inventory syncing. I also did an RFM analysis and found we have 18,000 'At Risk' customers representing $2.6M in historical value—implementing a simple automated win-back email could recover over $130k immediately. I packaged these insights into an automated dashboard so executives could track our AOV, which sits at $137, and monitor MoM growth without needing to write SQL."

---

## 9. 50 INTERVIEW QUESTIONS & ANSWERS

### Easy (1-10)
1. **What was the goal of this project?** To consolidate siloed e-commerce data to identify revenue leakage and customer retention opportunities.
2. **What language did you use for data cleaning?** Python, specifically the Pandas library.
3. **How many tables did you merge?** 8 separate tables.
4. **What is AOV?** Average Order Value. In this project, it was ~$137.
5. **How did you calculate total revenue?** Price multiplied by quantity for each order item, then summed.
6. **What does RFM stand for?** Recency, Frequency, Monetary value.
7. **What visualization tool did you use?** Plotly Dash for the interactive dashboard.
8. **What was the biggest revenue month?** November, up 71.8% over the average, due to Black Friday.
9. **How did you handle missing product categories?** Filled them with the string 'unknown' to preserve the revenue data.
10. **What is a primary key?** A unique identifier for a row, like `order_id` in the orders table.

### Medium (11-30)
11. **How did you handle multiple items in a single order?** I grouped the `order_items` table by `order_id` and `product_id`, aggregating the count of `order_item_id` to get the true quantity.
12. **Why did you use Left Joins instead of Inner Joins?** To ensure I didn't drop valid orders just because they were missing a product translation or review.
13. **How did you identify the dominant payment method?** Sorted payments by value descending, grouped by order, and took the `.first()` record.
14. **How did you calculate delivery time?** Subtracted `order_purchase_timestamp` from `order_delivered_customer_date`.
15. **What was the late delivery rate and its impact?** 8.0%, resulting in an estimated $105k lost in future CLV due to churn.
16. **How did you assign RFM scores?** I used Quintiles (`pd.qcut` in Python and `NTILE(5)` in SQL) to rank customers from 1 to 5.
17. **What defines a 'Champion' customer?** A score of 4 or 5 across Recency, Frequency, and Monetary metrics.
18. **How many Champions did you have and what was their impact?** 6,517 customers driving 13.5% ($1.78M) of revenue.
19. **What is the 'At Risk' segment?** Customers with a Recency score of 2. We had 18,576 of them.
20. **How did you identify revenue leakage?** I filtered SQL queries for orders with 'canceled' or 'unavailable' status, finding 3.0% leakage worth $396k.
21. **What is Cohort Analysis?** Grouping customers by their first purchase month and tracking their retention over subsequent months.
22. **What SQL function did you use for MoM growth?** The `LAG()` window function to compare current month revenue to the previous month.
23. **How did you calculate CLV?** AOV multiplied by Purchase Frequency multiplied by Customer Lifespan.
24. **Why is the average items per order important?** It was low (1.04). Increasing it via "Frequently Bought Together" widgets directly boosts AOV.
25. **What was the issue with Boleto payments?** It accounted for 17.6% of revenue but has high friction. I recommended pushing PIX to improve checkout completion.
26. **How did you build the dashboard?** Using Dash Bootstrap Components for layout and Plotly Express for charts, with `@callback` decorators for interactivity.
27. **What SQL clause is required when using aggregate functions?** `GROUP BY`.
28. **How did you find the top products by margin?** Estimated margin as 20% of price minus freight costs in SQL.
29. **Why drop orders with missing delivery dates?** If they weren't delivered, the revenue lifecycle wasn't completed, skewing retention and delivery analytics.
30. **How do you handle outliers in AOV?** While I didn't remove them here to reflect true total revenue, in a predictive model, I would cap them at the 99th percentile.

### Hard (31-45)
31. **Explain the exact Pandas syntax to create the RFM Recency metric.** `(snapshot_date - df.groupby('customer_unique_id')['order_purchase_timestamp'].max()).dt.days`.
32. **How does `pd.qcut` differ from `pd.cut`?** `qcut` divides data into equal-sized buckets based on quantiles, whereas `cut` divides data into equally spaced numeric bins.
33. **Explain the SQL logic for the Cohort Index.** `EXTRACT(year FROM age(activity_month, cohort_month)) * 12 + EXTRACT(month FROM age(activity_month, cohort_month))`.
34. **If a customer buys on Jan 31 and Feb 1, what is the cohort index?** Depending on the truncation, it could be month 0 and month 1, even though it's 1 day apart, because it relies on calendar months.
35. **How did you handle the Frequency metric clustering in RFM?** Because most customers bought only once, standard quantiles fail due to non-unique bin edges. I used the `.rank(method='first')` workaround before applying `qcut`.
36. **What is the risk of using Left Joins heavily?** If the right table has duplicates for the join key, it creates a Cartesian product, multiplying the rows and artificially inflating revenue.
37. **How did you prevent Cartesian products in this project?** By pre-aggregating the `order_items`, `payments`, and `reviews` tables to strictly one row per `order_id` before joining.
38. **Explain the difference between `customer_id` and `customer_unique_id`.** In Olist, `customer_id` is unique per *order* (like an order ticket), while `customer_unique_id` identifies the actual human across multiple orders.
39. **How would you optimize the `revenue_by_month.sql` query for a massive database?** Create a materialized view that aggregates daily revenue, and query the view rather than hitting the raw tables with `DATE_TRUNC` every time.
40. **In your dashboard, how does the callback work?** It listens to `Input` components (dropdowns), filters the global dataframe using those values, recalculates KPIs, updates Plotly figure objects, and returns them to `Output` components.
41. **How would you deploy this dashboard?** Containerize it with Docker and deploy to AWS Elastic Beanstalk or Heroku, using Gunicorn as the WSGI HTTP server.
42. **What is the business trade-off of offering the "Champions" a discount?** It reduces margin on users who were already going to buy. It's better to offer them exclusive access or non-monetary perks.
43. **Your retention rate formula excludes month 0. Why?** Month 0 is the acquisition month; retention is by definition 100%. Including it artificially inflates the average retention rate.
44. **How did you estimate Customer Lifespan from Churn?** Lifespan = 1 / Churn Rate. If churn is 50% per month, they stay for 2 months.
45. **What would cause the CLV calculation to be inaccurate?** Since E-commerce is non-contractual, predicting when a customer has churned is difficult. The 1/Churn formula is better suited for subscription models.

### FAANG Level (46-50)
46. **If you had 10 Terabytes of data, how would your pipeline change?** Pandas would run out of RAM. I would shift processing to Apache Spark (PySpark) or run ELT entirely in-warehouse using dbt on Snowflake/BigQuery.
47. **The RFM model is deterministic. How would you make it predictive?** I would train a machine learning model (like BG/NBD for transaction rate and Gamma-Gamma for monetary value) using the `lifetimes` Python library to predict actual future purchases instead of just looking backward.
48. **How would you statistically prove that late deliveries cause churn?** I would run a logistic regression with `churned` (0/1) as the dependent variable and `delivery_days`, `is_late`, and other controls (category, price) as independent variables to isolate the specific p-value and coefficient of lateness.
49. **Your SQL query uses `NTILE(5)` over the entire dataset. How would this perform in a distributed database?** Poorly. `NTILE()` requires a global sort over the `ORDER BY` column, bringing all data to a single node. I would use approximate quantiles specific to the database engine.
50. **Design an A/B test for the "Frequently Bought Together" widget.** Hypothesis: The widget increases AOV by 10%. Metrics: Primary is AOV; Secondary is Items/Order and Conversion Rate (to ensure it doesn't add friction). Randomize users by session ID. Calculate required sample size based on baseline AOV variance, run for 2-3 weeks to capture day-of-week seasonality, and use a two-sample t-test to check for statistical significance.

---

## 10. CONCEPTS GLOSSARY

- **AOV (Average Order Value):** 
  - *Beginner:* How much a customer spends on average per checkout. 
  - *Technical:* `SUM(revenue) / COUNT(DISTINCT order_id)`. 
  - *Advanced:* A key lever in unit economics. If CAC is $50 and Margin is 50%, AOV must be >$100 to be profitable.
- **CLV (Customer Lifetime Value):** 
  - *Beginner:* The total profit a customer brings over their entire relationship with us. 
  - *Technical:* `AOV * Frequency * Lifespan`. 
  - *Advanced:* Often modeled probabilistically in non-contractual retail using Pareto/NBD models.
- **Cohort Analysis:** 
  - *Beginner:* Grouping people by when they started and seeing if they stick around. 
  - *Technical:* Pivoting data by `first_purchase_month` vs `months_since_first_purchase`. 
  - *Advanced:* Essential for separating growth via acquisition from growth via retention.
- **RFM (Recency, Frequency, Monetary):** 
  - *Beginner:* A scoring system to find our best and worst customers. 
  - *Technical:* Binning customers into quintiles based on max date, distinct counts, and sum of spend. 
  - *Advanced:* A heuristic precursor to predictive CLV modeling.
- **Left Join:** 
  - *Beginner:* Combining two tables keeping everything from the first table. 
  - *Technical:* Returns all records from the left table, and the matched records from the right table; nulls if no match. 
  - *Advanced:* Must be used carefully in 1-to-many relationships to avoid unintended row multiplication (Cartesian fan-out).

---

## 11. WEAK AREAS AND HOW TO DEFEND THEM

**Weakness 1: Dropping null delivery dates.**
- *The Attack:* "You dropped data. Isn't that introducing bias?"
- *The Defense:* "Yes, dropping data is a last resort. However, since my primary goal was analyzing the completed revenue cycle and fulfillment KPIs, an order without a delivery date is either still in transit or lost. Including them would artificially skew the average delivery times. In a production environment, I would put these in a separate 'pending/investigate' table rather than dropping them."

**Weakness 2: Using 'unknown' for missing categories.**
- *The Attack:* "Why didn't you impute the missing categories based on price or seller?"
- *The Defense:* "Imputing categorical data via ML or heuristics is risky here because a $50 item could be a toy or a car part. By tagging it 'unknown', I preserve the revenue integrity of the dashboard without making false assumptions that could misguide the marketing team."

**Weakness 3: Dummy margin logic in SQL (20% - freight).**
- *The Attack:* "Your top_products.sql margin calculation is completely arbitrary."
- *The Defense:* "Absolutely. Because the dataset doesn't provide COGS (Cost of Goods Sold), true margin calculation is impossible. I implemented this dummy logic to demonstrate *how* I would write the SQL architecture if I had the COGS table. It serves as a structural placeholder."

**Weakness 4: Frequency clustering in RFM.**
- *The Attack:* "If 80% of users bought once, how can you split them into 5 Frequency buckets?"
- *The Defense:* "This is a known limitation of applying quintiles to highly skewed e-commerce frequency. To solve the programmatic error of duplicate bin edges, I used the `.rank(method='first')` technique. While it forces mathematical bins, the business interpretation relies heavily on the resulting segments (like 'One-Time Buyers'), which still cluster accurately at the bottom."

---

## 12. RESUME BULLETS EXPLAINED

**Bullet 1:** *Designed and deployed an End-to-End Revenue Intelligence Platform analyzing 100,000+ orders, utilizing Python (Pandas) to merge 8 siloed databases and eliminate data redundancy.*
- **What it means:** You built the `cleaning.py` script. You understand how to take messy Kaggle CSVs and turn them into a clean analytics table using Left Joins and aggregations.
- **How to defend:** Explain the aggregation of `order_items` to prevent Cartesian products.

**Bullet 2:** *Developed an RFM segmentation algorithm mapping 90k+ customers into 7 actionable tiers, identifying $1.78M in revenue driven by top-tier 'Champions'.*
- **What it means:** You wrote `rfm.py`. You know how to use `pd.qcut` and create business logic (if R>=4 and F>=4...).
- **How to defend:** Walk through exactly how Recency is calculated (Snapshot date - max purchase date) and explain the business action for Champions (VIP tiers, not discounts).

**Bullet 3:** *Engineered advanced SQL models using CTEs and Window Functions to calculate Cohort Retention, Month-over-Month growth, and uncover $396k in operational revenue leakage.*
- **What it means:** You wrote the scripts in the `sql/` folder.
- **How to defend:** Be ready to write the `LAG()` function on a whiteboard for MoM growth, and explain how filtering for `order_status IN ('canceled', 'unavailable')` found the leakage.

**Bullet 4:** *Built an interactive Plotly Dash executive dashboard to monitor core KPIs (AOV, CLV, Retention), translating raw data into strategic C-suite insights.*
- **What it means:** You built `executive_summary.py`. You understand UI callbacks and data visualization best practices.
- **How to defend:** Explain why you chose a Donut chart for categorical market share and a Line chart with a filled area for time-series revenue trends. Explain how the `@callback` decorator filters the dataframe dynamically.
