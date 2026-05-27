import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import os

def calculate_rfm():
    print("Loading data...")
    df = pd.read_csv('data/cleaned_master.csv')
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    
    print("Calculating RFM metrics...")
    # Set snapshot date to 1 day after the max date in the dataset
    snapshot_date = df['order_purchase_timestamp'].max() + pd.Timedelta(days=1)
    
    # Calculate R, F, M
    rfm = df.groupby('customer_unique_id').agg(
        Recency=('order_purchase_timestamp', lambda x: (snapshot_date - x.max()).days),
        Frequency=('order_id', 'nunique'),
        Monetary=('revenue', 'sum')
    ).reset_index()
    
    print("Scoring using quintiles...")
    # 5 is best, 1 is worst.
    # For Recency, lower days is better (5), higher days is worse (1).
    # For Frequency and Monetary, higher is better (5), lower is worse (1).
    # Note: Frequency might have many 1s, so qcut might fail if duplicates drop. Use rank(method='first') or cut.
    
    rfm['R_Score'] = pd.qcut(rfm['Recency'], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    
    # Handle Frequency: since most are 1, qcut on frequency directly might error.
    # We will just rank it or assign manually if f=1 -> 1, f=2 -> 3, f>2 -> 5, etc.
    # Actually, rank method='first' allows qcut.
    freq_ranks = rfm['Frequency'].rank(method='first')
    rfm['F_Score'] = pd.qcut(freq_ranks, q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    
    monetary_ranks = rfm['Monetary'].rank(method='first')
    rfm['M_Score'] = pd.qcut(monetary_ranks, q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    
    # Combine scores
    rfm['RFM_Score'] = rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)
    
    print("Assigning segments...")
    def assign_segment(row):
        r, f, m = row['R_Score'], row['F_Score'], row['M_Score']
        # Segment logic
        if r >= 4 and f >= 4 and m >= 4:
            return 'Champions'
        elif r >= 3 and f >= 3:
            return 'Loyal'
        elif r >= 4 and f <= 2:
            return 'New Customers'
        elif r >= 3 and f <= 3:
            return 'Potential Loyalists'
        elif r == 2:
            return 'At Risk'
        elif r == 1 and f >= 2:
            return 'Lost'
        elif r == 1 and f == 1:
            return 'One-Time Buyers'
        else:
            return 'Other'
            
    rfm['Segment'] = rfm.apply(assign_segment, axis=1)
    
    # Let's see distribution
    print(rfm['Segment'].value_counts())
    
    os.makedirs('reports/images', exist_ok=True)
    
    print("Generating charts...")
    # Bar Chart
    plt.figure(figsize=(10, 6))
    segment_counts = rfm['Segment'].value_counts().reset_index()
    segment_counts.columns = ['Segment', 'Count']
    sns.barplot(data=segment_counts, x='Count', y='Segment', palette='viridis')
    plt.title('RFM Customer Segments Distribution')
    plt.xlabel('Number of Customers')
    plt.ylabel('Segment')
    plt.suptitle('Insight: A large portion of the customer base consists of one-time buyers.', fontsize=10, y=0.01)
    plt.tight_layout()
    plt.savefig('reports/images/rfm_distribution.png')
    plt.close()
    
    # Scatter Plot
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=rfm, x='Recency', y='Monetary', hue='Segment', palette='Set1', alpha=0.6, edgecolor=None)
    plt.title('Recency vs Monetary Value by Segment')
    plt.xlabel('Recency (days)')
    plt.ylabel('Monetary ($)')
    plt.yscale('log')
    plt.suptitle('Insight: Champions have low recency and high monetary value.', fontsize=10, y=0.01)
    plt.tight_layout()
    plt.savefig('reports/images/rfm_scatter.png')
    plt.close()
    
    rfm.to_csv('data/rfm_segments.csv', index=False)
    print("Saved RFM data to data/rfm_segments.csv")

if __name__ == '__main__':
    calculate_rfm()
