import streamlit as st
import pandas as pd
import numpy as np

# Set premium page layout
st.set_page_config(
    page_title="Food Delivery Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom styling for premium UI look
st.markdown("""
    <style>
        .main {
            background-color: #0e1117;
            color: #fafafa;
        }
        .metric-card {
            background-color: #1e222b;
            border-radius: 10px;
            padding: 15px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
            border-left: 5px solid #ff4b4b;
        }
        .metric-title {
            font-size: 0.9rem;
            color: #888;
            text-transform: uppercase;
        }
        .metric-value {
            font-size: 1.8rem;
            font-weight: bold;
            color: #fff;
        }
    </style>
""", unsafe_allow_html=True)

# Load data with caching
@st.cache_data
def load_data():
    # Load the CSV file
    df = pd.read_csv("synthetic_food_delivery_transactions.csv")
    
    # Clean/Convert timestamps
    datetime_cols = ['order_timestamp', 'delivery_timestamp', 'customer_signup_date']
    for col in datetime_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
            
    # Handle missing values or cleanup if needed
    return df

# Main Title & Subtitle
st.title("Food Delivery Transactions Dashboard")
st.markdown("An interactive dashboard to explore transaction logs, delivery performance, and revenue insights.")

# Load dataset
try:
    with st.spinner("Loading dataset..."):
        df = load_data()
except Exception as e:
    st.error(f"Error loading the CSV dataset: {e}")
    st.stop()

# Filters horizontal section at the top
filter_col1, filter_col2, filter_col3 = st.columns(3)

# City Filter
if 'restaurant_city' in df.columns:
    cities = ['All'] + sorted(df['restaurant_city'].dropna().unique().tolist())
    selected_city = filter_col1.selectbox("Select Restaurant City", cities)
else:
    selected_city = 'All'

# Cuisine Filter
if 'restaurant_cuisine' in df.columns:
    cuisines = ['All'] + sorted(df['restaurant_cuisine'].dropna().unique().tolist())
    selected_cuisine = filter_col2.selectbox("Select Cuisine", cuisines)
else:
    selected_cuisine = 'All'

# Loyalty Tier Filter
if 'customer_loyalty_tier' in df.columns:
    tiers = ['All'] + sorted(df['customer_loyalty_tier'].dropna().unique().tolist())
    selected_tier = filter_col3.selectbox("Customer Loyalty Tier", tiers)
else:
    selected_tier = 'All'

# Filter Dataframe
filtered_df = df.copy()

if selected_city != 'All':
    filtered_df = filtered_df[filtered_df['restaurant_city'] == selected_city]
if selected_cuisine != 'All':
    filtered_df = filtered_df[filtered_df['restaurant_cuisine'] == selected_cuisine]
if selected_tier != 'All':
    filtered_df = filtered_df[filtered_df['customer_loyalty_tier'] == selected_tier]

# Calculate metrics
total_orders = len(filtered_df)
completed_orders = len(filtered_df[filtered_df['order_status'] == 'completed']) if 'order_status' in filtered_df.columns else total_orders

if 'total_amount' in filtered_df.columns:
    total_rev = filtered_df['total_amount'].sum()
    avg_order = filtered_df['total_amount'].mean()
else:
    total_rev, avg_order = 0, 0
    
if 'tip' in filtered_df.columns:
    total_tips = filtered_df['tip'].sum()
else:
    total_tips = 0

# Metrics Layout
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="Total Orders", value=f"{total_orders:,}")
with col2:
    st.metric(label="Completed Orders", value=f"{completed_orders:,}")
with col3:
    st.metric(label="Total Revenue", value=f"${total_rev:,.2f}")
with col4:
    st.metric(label="Avg Order Value", value=f"${avg_order:.2f}")

# Performance Section
st.header("Delivery & Cuisine Performance")

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Orders by Cuisine Type")
    if 'restaurant_cuisine' in filtered_df.columns:
        cuisine_counts = filtered_df['restaurant_cuisine'].value_counts()
        st.bar_chart(cuisine_counts)
    else:
        st.info("Cuisine column not available.")
        
with col_right:
    st.subheader("Orders by Restaurant City")
    if 'restaurant_city' in filtered_df.columns:
        city_counts = filtered_df['restaurant_city'].value_counts()
        st.bar_chart(city_counts)
    else:
        st.info("City column not available.")

st.subheader("Delivery Duration vs. Estimated Time")
if 'delivery_duration_actual' in filtered_df.columns and 'delivery_duration_estimated' in filtered_df.columns:
    perf_data = filtered_df[['delivery_duration_actual', 'delivery_duration_estimated']].dropna().head(100)
    st.line_chart(perf_data)
else:
    st.info("Delivery duration columns not available.")
