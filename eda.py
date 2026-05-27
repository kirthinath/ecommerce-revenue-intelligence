# %% [markdown]
# # E-Commerce Exploratory Data Analysis
# This notebook covers the Exploratory Data Analysis for the Olist E-commerce dataset.

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import os
import warnings
warnings.filterwarnings('ignore')

# Create output directory for charts
os.makedirs('reports/images', exist_ok=True)

# %%
# Load cleaned data
print("Loading data...")
df = pd.read_csv('data/cleaned_master.csv')
df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
df['order_month'] = pd.to_datetime(df['order_month'])

# %% [markdown]
# ## 1. Top Products and Categories by Revenue

# %%
print("Generating Top Products and Categories...")
# Top 10 products
top_products = df.groupby('product_id')['revenue'].sum().nlargest(10).reset_index()
plt.figure(figsize=(10, 6))
sns.barplot(data=top_products, x='revenue', y='product_id', palette='viridis')
plt.title('Top 10 Products by Total Revenue')
plt.xlabel('Total Revenue')
plt.ylabel('Product ID')
plt.suptitle('Insight: A small number of products drive significant revenue.', fontsize=10, y=0.01)
plt.tight_layout()
plt.savefig('reports/images/top_10_products.png')
plt.close()

# Top 5 categories
top_categories = df.groupby('product_category_name_english')['revenue'].sum().nlargest(5).reset_index()
plt.figure(figsize=(10, 6))
sns.barplot(data=top_categories, x='revenue', y='product_category_name_english', palette='magma')
plt.title('Top 5 Categories by Total Revenue')
plt.xlabel('Total Revenue')
plt.ylabel('Category')
plt.suptitle('Insight: Health_beauty and watches_gifts are the highest revenue-generating categories.', fontsize=10, y=0.01)
plt.tight_layout()
plt.savefig('reports/images/top_5_categories.png')
plt.close()

# %% [markdown]
# ## 2. Monthly Revenue Trend with MoM Growth

# %%
print("Generating Monthly Revenue Trend...")
monthly_rev = df.groupby('order_month')['revenue'].sum().reset_index()
monthly_rev = monthly_rev[monthly_rev['order_month'] < '2018-09-01'] # Drop incomplete month
monthly_rev['MoM_Growth'] = monthly_rev['revenue'].pct_change() * 100

fig, ax1 = plt.subplots(figsize=(12, 6))
sns.lineplot(data=monthly_rev, x='order_month', y='revenue', ax=ax1, color='blue', marker='o')
ax1.set_title('Monthly Revenue Trend (2016-2018)')
ax1.set_xlabel('Month')
ax1.set_ylabel('Revenue ($)')

# Annotate MoM growth
for i in range(1, len(monthly_rev)):
    if not np.isnan(monthly_rev['MoM_Growth'].iloc[i]):
        ax1.annotate(f"{monthly_rev['MoM_Growth'].iloc[i]:.0f}%", 
                     (monthly_rev['order_month'].iloc[i], monthly_rev['revenue'].iloc[i]),
                     textcoords="offset points", xytext=(0,10), ha='center', fontsize=8)

plt.suptitle('Insight: Strong seasonal spikes observed around November (Black Friday).', fontsize=10, y=0.01)
plt.tight_layout()
plt.savefig('reports/images/monthly_revenue_trend.png')
plt.close()

# %% [markdown]
# ## 3. Heatmap: Revenue by Category x Month

# %%
print("Generating Revenue Heatmap...")
top_cat_names = top_categories['product_category_name_english'].tolist()
df_top_cat = df[df['product_category_name_english'].isin(top_cat_names)]
df_top_cat['month_str'] = df_top_cat['order_month'].dt.strftime('%Y-%m')

heatmap_data = df_top_cat.pivot_table(index='product_category_name_english', 
                                      columns='month_str', 
                                      values='revenue', 
                                      aggfunc='sum').fillna(0)

plt.figure(figsize=(14, 6))
sns.heatmap(heatmap_data, cmap='YlGnBu', annot=False)
plt.title('Revenue by Top Categories x Month')
plt.xlabel('Month')
plt.ylabel('Category')
plt.suptitle('Insight: Consistent revenue growth across top categories until late 2018.', fontsize=10, y=0.01)
plt.tight_layout()
plt.savefig('reports/images/category_month_heatmap.png')
plt.close()

# %% [markdown]
# ## 4. New vs Repeat Customers

# %%
print("Generating New vs Repeat Customers...")
# Identify first purchase date per customer
customer_first = df.groupby('customer_unique_id')['order_purchase_timestamp'].min().reset_index()
customer_first.columns = ['customer_unique_id', 'first_purchase_date']

df = df.merge(customer_first, on='customer_unique_id', how='left')
df['is_repeat'] = df['order_purchase_timestamp'] > df['first_purchase_date']

# Overall Pie Chart
repeat_counts = df.groupby('order_id').first()['is_repeat'].value_counts()
plt.figure(figsize=(6, 6))
plt.pie(repeat_counts, labels=['New', 'Repeat'], autopct='%1.1f%%', colors=['#ff9999','#66b3ff'])
plt.title('New vs Repeat Orders')
plt.suptitle('Insight: The vast majority of orders are from new customers.', fontsize=10, y=0.01)
plt.savefig('reports/images/new_vs_repeat_pie.png')
plt.close()

# Monthly Line Chart
monthly_repeat = df.groupby(['order_month', 'is_repeat'])['order_id'].nunique().unstack().fillna(0)
monthly_repeat.columns = ['New', 'Repeat']
monthly_repeat.plot(figsize=(10, 6), marker='o')
plt.title('Monthly Orders: New vs Repeat')
plt.xlabel('Month')
plt.ylabel('Number of Orders')
plt.suptitle('Insight: New customer acquisition drives volume, with low repeat rates.', fontsize=10, y=0.01)
plt.tight_layout()
plt.savefig('reports/images/new_vs_repeat_monthly.png')
plt.close()

# %% [markdown]
# ## 5. Average Delivery Days by State

# %%
print("Generating Delivery Days Map...")
import urllib.request
import json
url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"
try:
    with urllib.request.urlopen(url) as response:
        brazil_geojson = json.loads(response.read().decode())
        
    state_delivery = df.groupby('customer_state')['delivery_days'].mean().reset_index()
    
    fig = px.choropleth(state_delivery, 
                        geojson=brazil_geojson, 
                        locations='customer_state', 
                        featureidkey='properties.sigla',
                        color='delivery_days',
                        color_continuous_scale='Reds',
                        title='Average Delivery Days by State')
    fig.update_geos(fitbounds="locations", visible=False)
    fig.add_annotation(text="Insight: Northern states experience significantly longer delivery times.",
                      xref="paper", yref="paper", x=0.5, y=-0.1, showarrow=False)
    fig.write_image("reports/images/delivery_days_map.png")
except Exception as e:
    print(f"Could not generate map: {e}")

# %% [markdown]
# ## 6. Customer Purchase Frequency Distribution

# %%
print("Generating Purchase Frequency Distribution...")
freq = df.groupby('customer_unique_id')['order_id'].nunique()
plt.figure(figsize=(10, 6))
sns.histplot(freq, bins=range(1, 10), discrete=True)
plt.title('Customer Purchase Frequency Distribution')
plt.xlabel('Number of Orders')
plt.ylabel('Number of Customers')
plt.yscale('log') # Log scale to show the tail
plt.suptitle('Insight: Most customers only purchase once (log scale applied).', fontsize=10, y=0.01)
plt.tight_layout()
plt.savefig('reports/images/purchase_frequency.png')
plt.close()

print("EDA Complete. Charts saved to reports/images/")
