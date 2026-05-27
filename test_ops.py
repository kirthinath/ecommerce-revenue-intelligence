import sys
sys.path.append('dashboard')
from data_loader import get_data, filter_data
import pandas as pd
import urllib.request
import json
import plotly.express as px

df = get_data()
df_filtered = filter_data(df, 'All', 'All', 'All')

url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"
with urllib.request.urlopen(url) as response:
    brazil_geojson = json.loads(response.read().decode())
    
state_late = df_filtered.groupby('customer_state')['is_late_delivery'].mean().reset_index()
state_late['is_late_delivery'] = state_late['is_late_delivery'] * 100

print("Generating map")
fig_map = px.choropleth(state_late, 
                    geojson=brazil_geojson, 
                    locations='customer_state', 
                    featureidkey='properties.sigla',
                    color='is_late_delivery',
                    color_continuous_scale='Reds',
                    title='Late Delivery % by State',
                    template='plotly_dark')
print("Map success")
