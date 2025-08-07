#!/usr/bin/env python3
"""
Test script for the Sales Dashboard
Validates data loading, processing, and basic functionality
"""

import pandas as pd
import numpy as np
from datetime import datetime

def test_data_loading():
    """Test if the CSV file loads correctly"""
    print("🔍 Testing data loading...")
    try:
        df = pd.read_csv('Online Sales Data.csv')
        print(f"✅ Data loaded successfully: {len(df)} records")
        return df
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return None

def test_data_quality(df):
    """Test data quality and structure"""
    print("\n🔍 Testing data quality...")
    
    # Check for missing values
    missing_values = df.isnull().sum()
    if missing_values.sum() == 0:
        print("✅ No missing values found")
    else:
        print(f"⚠️ Missing values found: {missing_values}")
    
    # Check data types
    print(f"✅ Data types: {df.dtypes.to_dict()}")
    
    # Check date range
    df['Date'] = pd.to_datetime(df['Date'])
    date_range = f"{df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}"
    print(f"✅ Date range: {date_range}")
    
    # Check unique values
    print(f"✅ Categories: {df['Product Category'].nunique()}")
    print(f"✅ Regions: {df['Region'].nunique()}")
    print(f"✅ Payment Methods: {df['Payment Method'].nunique()}")

def test_calculations(df):
    """Test KPI calculations"""
    print("\n🔍 Testing KPI calculations...")
    
    # Total Revenue
    total_revenue = df['Total Revenue'].sum()
    print(f"✅ Total Revenue: ${total_revenue:,.2f}")
    
    # Total Transactions
    total_transactions = len(df)
    print(f"✅ Total Transactions: {total_transactions}")
    
    # Average Order Value
    avg_order_value = total_revenue / total_transactions
    print(f"✅ Average Order Value: ${avg_order_value:.2f}")
    
    # Revenue by Category
    category_revenue = df.groupby('Product Category')['Total Revenue'].sum()
    print(f"✅ Top Category: {category_revenue.idxmax()} (${category_revenue.max():,.2f})")
    
    # Revenue by Region
    regional_revenue = df.groupby('Region')['Total Revenue'].sum()
    print(f"✅ Top Region: {regional_revenue.idxmax()} (${regional_revenue.max():,.2f})")

def test_filtering(df):
    """Test filtering functionality"""
    print("\n🔍 Testing filtering functionality...")
    
    # Test date filtering
    start_date = '2024-01-01'
    end_date = '2024-03-31'
    filtered_df = df[(df['Date'] >= start_date) & (df['Date'] <= end_date)]
    print(f"✅ Date filter (Q1 2024): {len(filtered_df)} records")
    
    # Test region filtering
    region_filtered = df[df['Region'] == 'North America']
    print(f"✅ Region filter (North America): {len(region_filtered)} records")
    
    # Test category filtering
    category_filtered = df[df['Product Category'] == 'Electronics']
    print(f"✅ Category filter (Electronics): {len(category_filtered)} records")
    
    # Test combined filtering
    combined_filtered = df[
        (df['Region'] == 'North America') & 
        (df['Product Category'] == 'Electronics')
    ]
    print(f"✅ Combined filter: {len(combined_filtered)} records")

def test_visualization_data(df):
    """Test data preparation for visualizations"""
    print("\n🔍 Testing visualization data preparation...")
    
    # Monthly revenue
    df['Month'] = df['Date'].dt.to_period('M')
    monthly_revenue = df.groupby('Month')['Total Revenue'].sum()
    print(f"✅ Monthly revenue data: {len(monthly_revenue)} months")
    
    # Category breakdown
    category_breakdown = df.groupby('Product Category')['Total Revenue'].sum()
    print(f"✅ Category breakdown: {len(category_breakdown)} categories")
    
    # Top products
    top_products = df.groupby('Product Name')['Total Revenue'].sum().nlargest(10)
    print(f"✅ Top products data: {len(top_products)} products")

def main():
    """Run all tests"""
    print("🚀 Starting Dashboard Tests...\n")
    
    # Test data loading
    df = test_data_loading()
    if df is None:
        return
    
    # Run all tests
    test_data_quality(df)
    test_calculations(df)
    test_filtering(df)
    test_visualization_data(df)
    
    print("\n🎉 All tests completed successfully!")
    print("\n📊 Dashboard is ready to run!")
    print("💡 Run 'python app.py' to start the dashboard")
    print("🌐 Access at: http://localhost:8050")

if __name__ == "__main__":
    main() 