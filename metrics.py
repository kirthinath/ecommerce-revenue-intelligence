import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import os

def calculate_metrics():
    print("Loading data...")
    df = pd.read_csv('data/cleaned_master.csv')
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    df['order_month'] = pd.to_datetime(df['order_month'])
    
    # Total Revenue and AOV
    total_revenue = df['revenue'].sum()
    total_orders = df['order_id'].nunique()
    total_customers = df['customer_unique_id'].nunique()
    
    aov = total_revenue / total_orders
    
    # Purchase Frequency
    purchase_freq = total_orders / total_customers
    
    # Cohort Analysis for Retention Rate
    print("Calculating Cohort Retention...")
    # Get first purchase month for each customer
    first_purchase = df.groupby('customer_unique_id')['order_month'].min().reset_index()
    first_purchase.columns = ['customer_unique_id', 'cohort_month']
    
    df = df.merge(first_purchase, on='customer_unique_id', how='left')
    
    # Calculate cohort index (number of months since first purchase)
    def get_date_int(dt_col):
        return dt_col.dt.year, dt_col.dt.month

    order_year, order_month = get_date_int(df['order_month'])
    cohort_year, cohort_month = get_date_int(df['cohort_month'])
    
    years_diff = order_year - cohort_year
    months_diff = order_month - cohort_month
    df['cohort_index'] = years_diff * 12 + months_diff
    
    cohort_data = df.groupby(['cohort_month', 'cohort_index'])['customer_unique_id'].nunique().reset_index()
    cohort_counts = cohort_data.pivot(index='cohort_month', columns='cohort_index', values='customer_unique_id')
    
    # Retention rate
    cohort_sizes = cohort_counts.iloc[:, 0]
    retention = cohort_counts.divide(cohort_sizes, axis=0)
    
    # Plot retention heatmap
    plt.figure(figsize=(16, 10))
    sns.heatmap(retention, annot=True, fmt='.0%', cmap='YlGnBu', vmin=0.0, vmax=0.1)
    plt.title('Monthly Cohort Retention Rate')
    plt.ylabel('Cohort Month')
    plt.xlabel('Months Since First Purchase')
    
    # Use strftime for index to make y-axis readable
    retention.index = retention.index.strftime('%Y-%m')
    
    os.makedirs('reports/images', exist_ok=True)
    plt.savefig('reports/images/cohort_retention_heatmap.png')
    plt.close()
    
    # Average monthly retention rate (excluding month 0)
    avg_retention = retention.iloc[:, 1:].mean().mean()
    churn_rate = 1 - avg_retention
    
    # Customer Lifespan = 1 / Churn Rate (in months)
    # If churn rate is 1.0 (no repeat), lifespan is 1 month.
    lifespan = 1 / churn_rate if churn_rate > 0 else 1.0
    
    # CLV
    clv = aov * purchase_freq * lifespan
    
    # Revenue by Payment Type
    payment_breakdown = df.groupby('payment_type')['revenue'].sum().sort_values(ascending=False)
    
    print("\n" + "="*40)
    print("BUSINESS METRICS SUMMARY")
    print("="*40)
    print(f"Total Revenue:       ${total_revenue:,.2f}")
    print(f"Total Orders:        {total_orders:,}")
    print(f"Total Customers:     {total_customers:,}")
    print(f"Average Order Value: ${aov:,.2f}")
    print(f"Purchase Frequency:  {purchase_freq:.2f}")
    print(f"Avg Monthly Ret. Rate: {avg_retention:.2%}")
    print(f"Churn Rate:          {churn_rate:.2%}")
    print(f"Avg Customer Lifespan: {lifespan:.2f} months")
    print(f"Customer Lifetime Val: ${clv:,.2f}")
    print("-" * 40)
    print("Revenue by Payment Type:")
    for ptype, rev in payment_breakdown.items():
        print(f"  {ptype.capitalize()}: ${rev:,.2f} ({(rev/total_revenue)*100:.1f}%)")
    print("="*40)
    
if __name__ == '__main__':
    calculate_metrics()
