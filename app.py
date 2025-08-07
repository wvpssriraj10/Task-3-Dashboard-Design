import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime

# Load and prepare data
df = pd.read_csv('Online Sales Data.csv')
df['Date'] = pd.to_datetime(df['Date'], format='%Y-%m-%d', errors='coerce')
df['Month'] = df['Date'].dt.to_period('M')
df['Month_Name'] = df['Date'].dt.strftime('%B %Y')

# Initialize the Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Sales Dashboard - Business Intelligence"

# Define color scheme
colors = {
    'primary': '#1f77b4',
    'secondary': '#ff7f0e', 
    'success': '#2ca02c',
    'danger': '#d62728',
    'warning': '#ff7f0e',
    'info': '#17a2b8',
    'light': '#f8f9fa',
    'dark': '#343a40'
}

# Navigation bar
navbar = dbc.NavbarSimple(
    brand="📊 Sales Dashboard",
    brand_href="#",
    color="primary",
    dark=True,
    className="mb-4"
)

# KPI Cards
def create_kpi_card(title, value, change, color="primary"):
    return dbc.Card([
        dbc.CardBody([
            html.H4(title, className="card-title text-muted"),
            html.H2(f"${value:,.0f}", className=f"text-{color}"),
            html.P(f"{change:+.1f}% vs previous period", className="text-muted")
        ])
    ], className="mb-3")

# Filters
filters = dbc.Card([
    dbc.CardBody([
        html.H5("Filters", className="card-title"),
        dbc.Row([
            dbc.Col([
                html.Label("Date Range"),
                dcc.DatePickerRange(
                    id='date-picker',
                    start_date=df['Date'].min(),
                    end_date=df['Date'].max(),
                    display_format='YYYY-MM-DD'
                )
            ], width=3),
            dbc.Col([
                html.Label("Region"),
                dcc.Dropdown(
                    id='region-filter',
                    options=[{'label': region, 'value': region} for region in df['Region'].unique()],
                    value=df['Region'].unique(),
                    multi=True,
                    placeholder="Select Regions"
                )
            ], width=3),
            dbc.Col([
                html.Label("Product Category"),
                dcc.Dropdown(
                    id='category-filter',
                    options=[{'label': cat, 'value': cat} for cat in df['Product Category'].unique()],
                    value=df['Product Category'].unique(),
                    multi=True,
                    placeholder="Select Categories"
                )
            ], width=3),
            dbc.Col([
                html.Label("Payment Method"),
                dcc.Dropdown(
                    id='payment-filter',
                    options=[{'label': method, 'value': method} for method in df['Payment Method'].unique()],
                    value=df['Payment Method'].unique(),
                    multi=True,
                    placeholder="Select Payment Methods"
                )
            ], width=3)
        ])
    ])
], className="mb-4")

# Main layout
app.layout = dbc.Container([
    navbar,
    
    # Filters
    filters,
    
    # KPI Row
    dbc.Row([
        dbc.Col(html.Div(id='total-revenue-kpi'), width=3),
        dbc.Col(html.Div(id='total-transactions-kpi'), width=3),
        dbc.Col(html.Div(id='avg-order-value-kpi'), width=3),
        dbc.Col(html.Div(id='growth-rate-kpi'), width=3)
    ], className="mb-4"),
    
    # Charts Row 1
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Revenue Trend", className="card-title"),
                    dcc.Graph(id='revenue-trend-chart')
                ])
            ])
        ], width=8),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Revenue by Category", className="card-title"),
                    dcc.Graph(id='category-pie-chart')
                ])
            ])
        ], width=4)
    ], className="mb-4"),
    
    # Charts Row 2
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Regional Performance", className="card-title"),
                    dcc.Graph(id='regional-chart')
                ])
            ])
        ], width=6),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Payment Method Analysis", className="card-title"),
                    dcc.Graph(id='payment-chart')
                ])
            ])
        ], width=6)
    ], className="mb-4"),
    
    # Charts Row 3
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Top Products by Revenue", className="card-title"),
                    dcc.Graph(id='top-products-chart')
                ])
            ])
        ], width=12)
    ], className="mb-4"),
    
    # Data Table
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Transaction Details", className="card-title"),
                    html.Div(id='data-table')
                ])
            ])
        ], width=12)
    ])
    
], fluid=True)

# Callback to filter data
@callback(
    Output('total-revenue-kpi', 'children'),
    Output('total-transactions-kpi', 'children'),
    Output('avg-order-value-kpi', 'children'),
    Output('growth-rate-kpi', 'children'),
    Output('revenue-trend-chart', 'figure'),
    Output('category-pie-chart', 'figure'),
    Output('regional-chart', 'figure'),
    Output('payment-chart', 'figure'),
    Output('top-products-chart', 'figure'),
    Output('data-table', 'children'),
    Input('date-picker', 'start_date'),
    Input('date-picker', 'end_date'),
    Input('region-filter', 'value'),
    Input('category-filter', 'value'),
    Input('payment-filter', 'value')
)
def update_dashboard(start_date, end_date, regions, categories, payment_methods):
    # Filter data
    filtered_df = df.copy()
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['Date'] >= start_date) & (filtered_df['Date'] <= end_date)]
    
    if regions:
        filtered_df = filtered_df[filtered_df['Region'].isin(regions)]
    
    if categories:
        filtered_df = filtered_df[filtered_df['Product Category'].isin(categories)]
    
    if payment_methods:
        filtered_df = filtered_df[filtered_df['Payment Method'].isin(payment_methods)]
    
    # Calculate KPIs
    total_revenue = filtered_df['Total Revenue'].sum()
    total_transactions = len(filtered_df)
    avg_order_value = total_revenue / total_transactions if total_transactions > 0 else 0
    
    # Calculate growth rate (comparing first half vs second half of period)
    if len(filtered_df) > 0:
        mid_date = filtered_df['Date'].min() + (filtered_df['Date'].max() - filtered_df['Date'].min()) / 2
        first_half = filtered_df[filtered_df['Date'] <= mid_date]['Total Revenue'].sum()
        second_half = filtered_df[filtered_df['Date'] > mid_date]['Total Revenue'].sum()
        growth_rate = ((second_half - first_half) / first_half * 100) if first_half > 0 else 0
    else:
        growth_rate = 0
    
    # Create KPI cards
    revenue_kpi = create_kpi_card("Total Revenue", total_revenue, growth_rate, "success")
    transactions_kpi = create_kpi_card("Total Transactions", total_transactions, 0, "primary")
    aov_kpi = create_kpi_card("Average Order Value", avg_order_value, 0, "info")
    growth_kpi = create_kpi_card("Growth Rate", growth_rate, 0, "warning" if growth_rate < 0 else "success")
    
    # Revenue Trend Chart
    monthly_revenue = filtered_df.groupby('Month_Name')['Total Revenue'].sum().reset_index()
    revenue_trend = px.line(
        monthly_revenue, 
        x='Month_Name', 
        y='Total Revenue',
        title="Monthly Revenue Trend",
        color_discrete_sequence=[colors['primary']]
    )
    revenue_trend.update_layout(
        xaxis_title="Month",
        yaxis_title="Revenue ($)",
        showlegend=False,
        height=400
    )
    
    # Category Pie Chart
    category_revenue = filtered_df.groupby('Product Category')['Total Revenue'].sum().reset_index()
    category_pie = px.pie(
        category_revenue,
        values='Total Revenue',
        names='Product Category',
        title="Revenue by Category"
    )
    category_pie.update_layout(height=400)
    
    # Regional Performance Chart
    regional_data = filtered_df.groupby('Region')['Total Revenue'].sum().reset_index()
    regional_chart = px.bar(
        regional_data,
        x='Region',
        y='Total Revenue',
        title="Revenue by Region",
        color='Region',
        color_discrete_map={
            'North America': colors['primary'],
            'Europe': colors['secondary'],
            'Asia': colors['success']
        }
    )
    regional_chart.update_layout(
        xaxis_title="Region",
        yaxis_title="Revenue ($)",
        showlegend=False,
        height=400
    )
    
    # Payment Method Chart
    payment_data = filtered_df.groupby('Payment Method')['Total Revenue'].sum().reset_index()
    payment_chart = px.bar(
        payment_data,
        x='Payment Method',
        y='Total Revenue',
        title="Revenue by Payment Method",
        color='Payment Method',
        color_discrete_map={
            'Credit Card': colors['primary'],
            'PayPal': colors['secondary'],
            'Debit Card': colors['success']
        }
    )
    payment_chart.update_layout(
        xaxis_title="Payment Method",
        yaxis_title="Revenue ($)",
        showlegend=False,
        height=400
    )
    
    # Top Products Chart
    top_products = filtered_df.groupby('Product Name')['Total Revenue'].sum().nlargest(10).reset_index()
    top_products_chart = px.bar(
        top_products,
        x='Total Revenue',
        y='Product Name',
        orientation='h',
        title="Top 10 Products by Revenue",
        color='Total Revenue',
        color_continuous_scale='Blues'
    )
    top_products_chart.update_layout(
        xaxis_title="Revenue ($)",
        yaxis_title="Product",
        height=500
    )
    
    # Data Table
    table_data = filtered_df.head(10)[['Date', 'Product Name', 'Product Category', 'Units Sold', 'Unit Price', 'Total Revenue', 'Region', 'Payment Method']]
    table = dbc.Table.from_dataframe(
        table_data,
        striped=True,
        bordered=True,
        hover=True,
        responsive=True
    )
    
    return revenue_kpi, transactions_kpi, aov_kpi, growth_kpi, revenue_trend, category_pie, regional_chart, payment_chart, top_products_chart, table

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050) 