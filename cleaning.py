import pandas as pd
import numpy as np
import os

def clean_data():
    raw_dir = 'data/raw/'
    out_dir = 'data/'
    
    print("Loading datasets...")
    orders = pd.read_csv(os.path.join(raw_dir, 'olist_orders_dataset.csv'))
    order_items = pd.read_csv(os.path.join(raw_dir, 'olist_order_items_dataset.csv'))
    customers = pd.read_csv(os.path.join(raw_dir, 'olist_customers_dataset.csv'))
    products = pd.read_csv(os.path.join(raw_dir, 'olist_products_dataset.csv'))
    payments = pd.read_csv(os.path.join(raw_dir, 'olist_order_payments_dataset.csv'))
    reviews = pd.read_csv(os.path.join(raw_dir, 'olist_order_reviews_dataset.csv'))
    sellers = pd.read_csv(os.path.join(raw_dir, 'olist_sellers_dataset.csv'))
    translation = pd.read_csv(os.path.join(raw_dir, 'product_category_name_translation.csv'))
    
    print("Removing duplicates in orders...")
    orders = orders.drop_duplicates(subset=['order_id'])
    
    print("Aggregating order_items to get quantity...")
    # Group by order and product to get quantity
    items_grouped = order_items.groupby(['order_id', 'product_id', 'seller_id']).agg(
        price=('price', 'max'),
        freight_value=('freight_value', 'sum'),
        quantity=('order_item_id', 'count')
    ).reset_index()
    
    # Calculate revenue per item group
    items_grouped['revenue'] = items_grouped['price'] * items_grouped['quantity']
    
    print("Aggregating payments and reviews...")
    # Get dominant payment type per order
    payments_agg = payments.sort_values(by='payment_value', ascending=False).groupby('order_id').first().reset_index()[['order_id', 'payment_type']]
    
    # Get mean review score per order
    reviews_agg = reviews.groupby('order_id')['review_score'].mean().reset_index()
    
    print("Merging datasets...")
    # Merge chain
    df = items_grouped.merge(orders, on='order_id', how='left')
    df = df.merge(customers, on='customer_id', how='left')
    df = df.merge(products, on='product_id', how='left')
    df = df.merge(translation, on='product_category_name', how='left')
    df = df.merge(payments_agg, on='order_id', how='left')
    df = df.merge(reviews_agg, on='order_id', how='left')
    df = df.merge(sellers, on='seller_id', how='left')
    
    print("\nMissing values before cleaning:")
    missing_pct = (df.isnull().sum() / len(df)) * 100
    print(missing_pct[missing_pct > 0].to_string())
    
    print("\nHandling missing values...")
    # Fill product category with 'unknown'
    df['product_category_name_english'] = df['product_category_name_english'].fillna('unknown')
    # Drop rows without critical order dates
    df = df.dropna(subset=['order_approved_at', 'order_delivered_customer_date'])
    
    print("\nFixing dtypes...")
    date_cols = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date', 
                 'order_delivered_customer_date', 'order_estimated_delivery_date']
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors='coerce')
        
    df['price'] = df['price'].astype(float)
    df['revenue'] = df['revenue'].astype(float)
    
    print("Engineering features...")
    df['order_month'] = df['order_purchase_timestamp'].dt.to_period('M').dt.to_timestamp()
    df['order_year'] = df['order_purchase_timestamp'].dt.year
    df['delivery_days'] = (df['order_delivered_customer_date'] - df['order_purchase_timestamp']).dt.days
    df['is_late_delivery'] = (df['order_delivered_customer_date'] > df['order_estimated_delivery_date']).astype(int)
    
    print(f"Final dataset shape: {df.shape}")
    
    out_path = os.path.join(out_dir, 'cleaned_master.csv')
    df.to_csv(out_path, index=False)
    print(f"Cleaned dataset saved to {out_path}")

if __name__ == '__main__':
    clean_data()
