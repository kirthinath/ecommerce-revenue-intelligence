# E-Commerce Revenue Intelligence Platform

### *Turning Raw Marketplace Transactions into Strategic Growth and Revenue Optimization*

---

## 📊 Live Interactive Dashboard
> [!TIP]
> **Explore the Interactive Visualization:** **[Tableau Public Dashboard](https://public.tableau.com/views/E-CommerceBusinessPerformanceAnalyticsDashboard/Dashboard1)**

[![Tableau Dashboard Screenshot](screenshots/dashboard.png)](https://public.tableau.com/views/E-CommerceBusinessPerformanceAnalyticsDashboard/Dashboard1)
*Click the image above to view and interact with the live dashboard on Tableau Public.*

---

## 💼 Business Problem
An e-commerce business operating on the Olist Brazilian marketplace is facing challenges with customer churn, severe shipping bottlenecks, and unrecovered revenue leakage. Without centralized analytical reporting, the executive leadership team lacks the visibility needed to optimize high-value customer cohorts, resolve regional logistics failures, and audit transaction payment preferences. 

This platform builds an end-to-end data intelligence system to segment customers, audit delivery performance, highlight product sales trends, and recover leaking revenue streams.

---

## 📈 Key Results
* **Total Revenue Audited**: **$13,219,225** across the Olist platform.
* **Average Order Value (AOV)**: **$137.04**, establishing a baseline for cart optimization.
* **Scale of Customers**: **93,343 unique customers** managing **100,181 orders** (2016–2018).
* **Customer Retention Rate**: **6%**, highlighting a highly transactional market and the urgent need for customer loyalty initiatives.
* **Identified Revenue Leakage**: **$396,000** lost directly to unfulfilled and canceled orders.
* **Actionable RFM Segments**: Segmented the customer base into **7 behavioral cohorts** to drive personalized marketing campaigns.
  * **Champion Customers**: **6,517 users** generating **$1.78M** in revenue.
  * **At-Risk Customers**: **18,576 users** worth **$2.68M** in highly vulnerable revenue.
* **Logistics Bottlenecks**: Discovered a severe **66% late delivery rate** impacting customers in Northern Brazil.
* **Payment Preference**: Confirmed credit cards are the dominant payment method, used in **78.91%** of transactions.

---

## ⚙️ Project Architecture
The platform processes multi-table relational data to output reports and load interactive dashboards:

```
┌──────────────────┐     ┌───────────────┐     ┌────────────────┐
│   Raw CSV Data   │ ──> │ Data Cleaning │ ──> │ SQLite Database│
│  (Olist Kaggle)  │     │   (Python)    │     │   (Warehouse)  │
└──────────────────┘     └───────────────┘     └────────────────┘
                                                       │
                                                       ▼
┌──────────────────┐     ┌───────────────┐     ┌────────────────┐
│ Tableau Public   │ <── │ Report Engine │ <── │  SQL Analytics │
│    Dashboard     │     │ (Plotly/PDF)  │     │ (CTEs/Cohorts) │
└──────────────────┘     └───────────────┘     └────────────────┘
```

---

## 📂 Project Structure
```
.
├── README.md
├── REVENUE_INTELLIGENCE_STUDY_GUIDE.md
├── cleaning.py
├── eda.py
├── metrics.py
├── rfm.py
├── requirements.txt
├── test_ops.py
├── data/
│   ├── .gitkeep
│   └── raw/
│       └── .gitkeep
├── notebooks/
│   └── eda.ipynb
├── reports/
│   ├── insights.py
│   ├── insights_report.md
│   └── images/
│       ├── category_month_heatmap.png
│       ├── cohort_retention_heatmap.png
│       ├── delivery_days_map.png
│       ├── monthly_revenue_trend.png
│       ├── new_vs_repeat_monthly.png
│       ├── new_vs_repeat_pie.png
│       ├── purchase_frequency.png
│       ├── rfm_distribution.png
│       ├── rfm_scatter.png
│       ├── top_10_products.png
│       └── top_5_categories.png
├── screenshots/
│   └── .gitkeep
└── sql/
    ├── category_performance.sql
    ├── clv_calculation.sql
    ├── cohort_retention.sql
    ├── revenue_by_month.sql
    ├── revenue_leakage.sql
    ├── rfm_segmentation.sql
    └── top_products.sql
```

---

## 🛠️ Tech Stack
| Tool / Library | Purpose |
| :--- | :--- |
| **Python & Pandas** | Data engineering, merging 9 relational tables, cleaning, and preprocessing. |
| **SQL (SQLite)** | Multi-stage analysis including cohort analysis, customer lifetime value (CLV), and database checks. |
| **Tableau Public** | Interactive dashboard design, geospatial mapping, and visual analytics reporting. |
| **Matplotlib & Seaborn** | Exploratory data analysis (EDA) and static distribution chart generation. |
| **Plotly Dash** | Programmatic local dashboard rendering. |
| **SQLAlchemy** | Bridging Python pandas structures directly into the SQLite database. |

---

## 📊 Dashboard Features
| Dashboard Sheet / Chart | Business Question Answered |
| :--- | :--- |
| **Executive KPI Summary Cards** | What is the total revenue, order volume, AOV, and customer retention rate? |
| **Monthly Revenue Trend** | How is revenue changing month-over-month, and where are seasonal peaks? |
| **RFM Segment Tree Map** | What is the distribution of our customer database across our 7 behavioral groups? |
| **Geospatial Late Delivery Map** | Which Brazilian states experience the worst shipping delays, and where should we audit logistics? |
| **Payment Breakdown Pie** | Which payment methods are chosen most by customers, and should we offer installment plans? |
| **Top Product Categories Bar** | Which categories drive the highest sales volume, and what is their average review score? |

---

## 💡 Key Business Insights

1. **High Churn Vulnerability**: The platform's overall retention rate stands at a low **6%**, signifying a highly transactional acquisition loop. Loyalty programs and post-purchase engagement are critical.
2. **The "Champions" Leverage**: A cohort of **6,517 Champion customers** (~7% of total) generates **$1.78M** (~13.5% of revenue). Protecting this cohort from competitor offerings is paramount.
3. **At-Risk Revenue Recovery**: **18,576 customers** worth **$2.68M** in cumulative historical sales are currently categorized as "At-Risk" or "About to Sleep." Targeted email re-engagement campaigns could recover significant revenue.
4. **Logistics Delays in Northern Regions**: Delivery performance is severely compromised in Northern Brazil, peaking at a **66% late delivery rate** in remote states. Carrier terms and distribution hubs in these regions must be audited.
5. **Credit Installments as a Driver**: Credit cards dominate transaction volume at **78.91%**. Offering seamless multi-month payment installments can increase AOV further.

---

## 🔍 SQL Queries
The repository includes **7 production-ready SQL scripts** located in the `sql/` directory to query metrics:

| SQL Query File | Business Question Answered |
| :--- | :--- |
| **[revenue_by_month.sql](file:///Users/kirthinathragunath/PROJECTS/ecommerce_intelligence/sql/revenue_by_month.sql)** | Calculates month-over-month total sales and growth. |
| **[top_products.sql](file:///Users/kirthinathragunath/PROJECTS/ecommerce_intelligence/sql/top_products.sql)** | Pinpoints the top-performing products by total revenue and unit volume. |
| **[category_performance.sql](file:///Users/kirthinathragunath/PROJECTS/ecommerce_intelligence/sql/category_performance.sql)** | Analyzes product category sales and review scores. |
| **[rfm_segmentation.sql](file:///Users/kirthinathragunath/PROJECTS/ecommerce_intelligence/sql/rfm_segmentation.sql)** | Scores and bins customers by Recency, Frequency, and Monetary parameters. |
| **[cohort_retention.sql](file:///Users/kirthinathragunath/PROJECTS/ecommerce_intelligence/sql/cohort_retention.sql)** | Performs a month-over-month customer retention cohort audit. |
| **[clv_calculation.sql](file:///Users/kirthinathragunath/PROJECTS/ecommerce_intelligence/sql/clv_calculation.sql)** | Tracks customer lifetime value estimates across the customer lifetime cycles. |
| **[revenue_leakage.sql](file:///Users/kirthinathragunath/PROJECTS/ecommerce_intelligence/sql/revenue_leakage.sql)** | Measures financial losses from cancelled and unfulfilled orders. |

---

## 🚀 Setup & Execution Instructions

Follow these steps to run the data pipeline on your local machine:

```bash
# 1. Clone the repository and enter the directory
git clone https://github.com/kirthinath/ecommerce-revenue-intelligence.git
cd ecommerce-revenue-intelligence

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install required packages
pip install -r requirements.txt

# 4. Download and unzip the raw Olist dataset (requires Kaggle API setup)
kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip

# 5. Run the data cleaning pipeline
python cleaning.py

# 6. Generate exploratory charts and analysis
python eda.py

# 7. Generate RFM segmentation groups
python rfm.py

# 8. Output pipeline summary metrics
python metrics.py

# 9. Generate the markdown business insights report
python reports/insights.py
```

---

## data Source
* **Dataset**: **[Olist Brazilian E-Commerce Dataset on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)**
* **Description**: Real, commercial marketplace data containing 100,000 orders from 2016 to 2018. It spans customer zip codes, review feedback scores, product specs, and payment structures.

---

## 🧠 Skills Demonstrated
* **Relational Data Engineering**: Resolving and merging complex, multi-table database schemas.
* **Advanced SQL**: Utilizing CTEs, window functions, and cohort analysis logic.
* **Customer Behavioral Analytics**: Building statistical RFM segmentations from scratch.
* **Geospatial & BI Dashboarding**: Structuring high-impact business views in Tableau with visual hierarchy.
* **Strategic Business Reporting**: Translating database logs into actionable marketing and logistics decisions.
