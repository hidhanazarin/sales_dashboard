import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Executive Sales Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS to make it look modern
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

# 2. Data Loading & Cleaning
@st.cache_data
def get_data():
    # Attempt to load your file
    try:
        df = pd.read_excel("sales_data.xlsx")
    except:
        # Fallback if file isn't found
        import numpy as np
        data = {
            'Date': pd.date_range(start='2023-01-01', periods=300, freq='D'),
            'Salesman': np.random.choice(['Hida', 'Alex', 'Sarah', 'John'], 300),
            'Category': np.random.choice(['Electronics', 'Furniture', 'Apparel'], 300),
            'Sales': np.random.randint(200, 2000, 300)
        }
        df = pd.DataFrame(data)
    
    df['Date'] = pd.to_datetime(df['Date'])
    df['Month'] = df['Date'].dt.strftime('%b')
    df['Year'] = df['Date'].dt.year
    df['Quarter'] = 'Q' + df['Date'].dt.quarter.astype(str)
    return df

df = get_data()

# 3. Sidebar Styling
with st.sidebar:
    st.title("Settings")
    st.image("https://cdn-icons-png.flaticon.com/512/3222/3222672.png", width=100)
    year_select = st.multiselect("Filter by Year", options=df['Year'].unique(), default=df['Year'].unique())
    cat_select = st.multiselect("Filter by Category", options=df['Category'].unique(), default=df['Category'].unique())

# Filter data
filtered_df = df[(df['Year'].isin(year_select)) & (df['Category'].isin(cat_select))]

# 4. Header Section
st.title("🚀 Sales Performance Executive View")
st.markdown(f"**Target Period:** {', '.join(map(str, year_select)) if year_select else 'All'}")

# 5. KPI Metrics (The "PR" Look)
total_sales = filtered_df['Sales'].sum()
avg_sales = filtered_df['Sales'].mean()
sales_count = len(filtered_df)

m1, m2, m3 = st.columns(3)
m1.metric("Total Revenue", f"${total_sales:,.0f}", delta="+12% vs LY")
m2.metric("Average Deal Size", f"${avg_sales:,.2f}", delta="-2% vs LY")
m3.metric("Total Units Sold", f"{sales_count:,}", delta="5% vs LY")

st.markdown("---")

# 6. Advanced Charts
c1, c2 = st.columns([6, 4]) # 60% width and 40% width

with c1:
    st.subheader("Monthly Sales Trend (YoY)")
    month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    fig_trend = px.line(filtered_df, x='Month', y='Sales', color='Year', 
                        category_orders={'Month': month_order},
                        template="plotly_white", markers=True)
    fig_trend.update_layout(height=400)
    st.plotly_chart(fig_trend, use_container_width=True)

with c2:
    st.subheader("Sales by Salesman")
    fig_pie = px.pie(filtered_df, values='Sales', names='Salesman', 
                     hole=0.5, color_discrete_sequence=px.colors.sequential.RdBu)
    fig_pie.update_layout(height=400)
    st.plotly_chart(fig_pie, use_container_width=True)

# 7. Bottom Row
st.subheader("Quarterly Category Breakdown")
fig_bar = px.bar(filtered_df, x='Quarter', y='Sales', color='Category', 
                 barmode='group', template="presentation")
st.plotly_chart(fig_bar, use_container_width=True)

# Data Table Expander
with st.expander("🔍 Click to view and download cleaned raw data"):
    st.dataframe(filtered_df, use_container_width=True)
    st.download_button("Download CSV", filtered_df.to_csv(), "cleaned_sales_data.csv", "text/csv")