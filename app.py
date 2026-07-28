from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import streamlit as st


# State codes for map-------------------------------------------------------------------------------------------
US_STATE_CODES = {
    'Alabama': 'AL', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA', 'Colorado': 'CO',
    'Connecticut': 'CT', 'Delaware': 'DE', 'Florida': 'FL', 'Georgia': 'GA', 'Idaho': 'ID',
    'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS', 'Kentucky': 'KY',
    'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD', 'Massachusetts': 'MA', 'Michigan': 'MI',
    'Minnesota': 'MN', 'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE',
    'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY',
    'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK', 'Oregon': 'OR',
    'Pennsylvania': 'PA', 'Rhode Island': 'RI', 'South Carolina': 'SC', 'South Dakota': 'SD',
    'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT', 'Vermont': 'VT', 'Virginia': 'VA',
    'Washington': 'WA', 'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY'
}


# Data ETL (extract, transform, load)--------------------------------------------------------------------------
def locate_dataset(filename: str = "storedata.csv") -> Path:
    """Find dataset"""
    base_dir = Path(__file__).resolve().parent
    search_paths = [
        base_dir / "data" / filename,
        base_dir / filename
    ]
    for path in search_paths:
        if path.exists():
            return path

    st.error(f"Dataset not found")
    st.stop()


@st.cache_data
def load_and_transform_data() -> pd.DataFrame:
    """Load CSV and transform dates"""
    file_path = locate_dataset()

    try:
        df = pd.read_csv(file_path, encoding='windows-1252')
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding='utf-8')

    # Date Transformations
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['Year'] = df['Order Date'].dt.year
    df['Quarter_Num'] = df['Order Date'].dt.quarter
    df['Month_Name'] = df['Order Date'].dt.strftime('%B')
    df['Quarter'] = 'Q' + df['Quarter_Num'].astype(str)
    df['YearQuarter'] = df['Year'].astype(str) + ' ' + df['Quarter']

    return df


def render_plotly_chart(fig, tick_angle: int = 0) -> None:
    """Layout for charts"""
    fig.update_layout(
        template='plotly_white',
        margin=dict(t=40, b=10, l=10, r=10)
    )
    if tick_angle:
        fig.update_xaxes(tickangle=tick_angle)
    st.plotly_chart(fig, use_container_width=True)


# Layout--------------------------------------------------------------------------------------------------------
st.set_page_config(page_title="Sales Analysis Dashboard", page_icon="📈", layout="wide")
st.title("📈 Sales Analysis Dashboard")

df_raw = load_and_transform_data()


# Category filter drop down menu--------------------------------------------------------------------------------
col_select, _ = st.columns([1, 2])
with col_select:
    selected_metric = st.selectbox(
        "📊 Select Primary Metric:",
        options=['Sales', 'Profit', 'Quantity', 'Discount'],
        index=0
    )

unit = "$" if selected_metric in ['Sales', 'Profit'] else ""

# Date/Product/Region filter drop down menu--------------------------------------------------------------------
with st.expander("🔍 Filter Dashboard Data", expanded=True):
    f_date, f_region, f_category = st.columns([2, 1, 1])

    # Date Range Slider
    min_date = df_raw['Order Date'].min().date()
    max_date = df_raw['Order Date'].max().date()
    
    with f_date:
        start_date, end_date = st.slider(
            "Select Date Range:",
            min_value=min_date,
            max_value=max_date,
            value=(min_date, max_date),
            format="YYYY-MM-DD"
        )

    # Region multi-Select
    with f_region:
        regions = df_raw['Region'].unique()
        selected_regions = st.multiselect("Select Region:", options=regions, default=regions)

    # Category multi-Select
    with f_category:
        categories = df_raw['Category'].unique()
        selected_categories = st.multiselect("Select Category:", options=categories, default=categories)

# Date, Region & Category filters
df = df_raw[
    (df_raw['Order Date'].dt.date >= start_date) &
    (df_raw['Order Date'].dt.date <= end_date) &
    (df_raw['Region'].isin(selected_regions)) &
    (df_raw['Category'].isin(selected_categories))
]

if df.empty:
    st.warning("No data found")
    st.stop()


# KPI stats------------------------------------------------------------------------------------------------------
total_val = df[selected_metric].sum()
avg_val = df[selected_metric].mean()
total_quantity = df['Quantity'].sum()
total_profit = df['Profit'].sum()
total_orders = df['Order ID'].nunique()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(f"Total {selected_metric}", f"{unit}{total_val/1e3:,.1f}K")
c2.metric(f"Avg {selected_metric} / Order", f"{unit}{avg_val:,.2f}")
c3.metric("Total Units Sold", f"{total_quantity/1e3:,.1f}K")
c4.metric("Total Profit", f"${total_profit/1e3:,.1f}K")
c5.metric("Total Orders", f"{total_orders:,}")

st.divider()

# Middle row charts------------------------------------------------------------------------------------------------
m1, m2, m3, m4 = st.columns([1, 1, 1, 1.3])

# 1- Pie
with m1:
    fig_reg = px.pie(
        df, values=selected_metric, names='Region',
        title=f'<b>{selected_metric} by Region</b>',
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig_reg.update_traces(textposition='inside', textinfo='label+percent')
    fig_reg.update_layout(showlegend=False)
    render_plotly_chart(fig_reg)

# 2- Bar
with m2:
    cat_df = df.groupby('Category', as_index=False)[selected_metric].sum()
    fig_cat = px.bar(
        cat_df, x='Category', y=selected_metric,
        title=f'<b>{selected_metric} by Category</b>',
        color_discrete_sequence=['#3b82f6']
    )
    render_plotly_chart(fig_cat)

# 3- Donut
with m3:
    fig_seg = px.pie(
        df, values=selected_metric, names='Segment',
        title=f'<b>{selected_metric} by Segment</b>',
        hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_seg.update_traces(textposition='inside', textinfo='label+percent')
    fig_seg.update_layout(showlegend=False)
    render_plotly_chart(fig_seg)

# 4- Sub-Category
with m4:
    st.markdown(f"**{selected_metric} by Sub-Category (Matplotlib)**")
    
    sub_df = (
        df.groupby('Sub-Category')[selected_metric]
        .sum()
        .sort_values(ascending=True)
    )

    fig, ax = plt.subplots(figsize=(5, 3.8))
    bars = ax.barh(sub_df.index, sub_df.values, color='#60a5fa', edgecolor='none')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#cbd5e1')
    ax.spines['bottom'].set_color('#cbd5e1')
    ax.xaxis.grid(True, linestyle='--', alpha=0.5, color='#e2e8f0')
    ax.set_axisbelow(True)
    ax.tick_params(axis='both', which='both', length=0, labelsize=8)

    for bar in bars:
        width = bar.get_width()
        label_text = f"{unit}{width/1e3:,.1f}K" if width >= 1e3 else f"{unit}{width:,.0f}"
        ax.annotate(
            label_text,
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(3, 0),
            textcoords="offset points",
            ha='left', va='center',
            fontsize=7, color='#334155'
        )

    plt.tight_layout()
    st.pyplot(fig, clear_figure=True)

st.divider()

# Bottom row----------------------------------------------------------------------------------------------------
b1, b2 = st.columns([1, 1.2])

# 1- Map
with b1:
    state_df = df.groupby('State', as_index=False)[selected_metric].sum()
    state_df['State_Code'] = state_df['State'].map(US_STATE_CODES)

    fig_map = px.choropleth(
        state_df,
        locations='State_Code',
        locationmode="USA-states",
        color=selected_metric,
        scope="usa",
        hover_name='State', 
        hover_data={'State_Code': False},
        title=f'<b>{selected_metric} by State</b>',
        color_continuous_scale="Blues"
    )
    render_plotly_chart(fig_map)

# 2- Quarterly area chart
with b2:
    trend_df = (
        df.groupby(['Year', 'Quarter_Num', 'YearQuarter', 'Region'], as_index=False)[selected_metric]
        .sum()
        .sort_values(by=['Year', 'Quarter_Num'])
    )

    fig_area = px.area(
        trend_df,
        x='YearQuarter',
        y=selected_metric,
        color='Region',
        title=f'<b>{selected_metric} Trend by Year, Quarter & Region</b>',
        color_discrete_sequence=px.colors.qualitative.Plotly
    )
    render_plotly_chart(fig_area, tick_angle=-45)