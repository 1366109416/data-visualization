# sections/overview.py
# 概览分析模块 - KPI指标和高级趋势分析

import streamlit as st
import pandas as pd
from utils.viz import create_time_series_chart, create_metric_display
from datetime import timedelta

def display_overview(filtered_data):
    """
    显示概览分析页面 - 核心KPI和高级趋势
    """
    st.header("业务概览分析")
    
    # 数据验证
    if filtered_data.empty:
        st.warning("当前筛选条件下无可用数据")
        return
    
    # KPI指标行
    display_kpi_metrics(filtered_data)
    
    # 时间趋势分析
    display_time_trends(filtered_data)
    
    # 快速洞察
    display_quick_insights(filtered_data)

def display_kpi_metrics(filtered_data):
    """
    显示关键绩效指标卡片
    """
    st.subheader("")
    
    # 计算当前期指标
    current_sales = filtered_data['销售金额'].sum()
    current_profit = filtered_data['利润'].sum()
    current_customers = filtered_data['客户数量'].sum()
    avg_order_value = filtered_data['客单价'].mean()
    
    # 计算对比期数据
    comparison_data = calculate_comparison_period(filtered_data)
    
    # 创建指标布局
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        sales_delta = current_sales - comparison_data['sales'] if comparison_data is not None else None
        create_metric_display(current_sales, "销售总额", sales_delta, "currency")
    
    with col2:
        profit_delta = current_profit - comparison_data['profit'] if comparison_data is not None else None
        create_metric_display(current_profit, "利润总额", profit_delta, "currency")
    
    with col3:
        customers_delta = current_customers - comparison_data['customers'] if comparison_data is not None else None
        create_metric_display(current_customers, "客户总数", customers_delta)
    
    with col4:
        create_metric_display(avg_order_value, "平均客单价", None, "currency")
    
    # 二级指标
    col5, col6, col7, col8 = st.columns(4)
    
    with col5:
        total_orders = filtered_data['订单数量'].sum()
        create_metric_display(total_orders, "订单总数", None)
    
    with col6:
        total_quantity = filtered_data['购买的产品数量'].sum()
        create_metric_display(total_quantity, "销售件数", None)
    
    with col7:
        overall_margin = (current_profit / current_sales) * 100 if current_sales > 0 else 0
        create_metric_display(overall_margin, "整体毛利率", None, "percentage")
    
    with col8:
        items_per_order = total_quantity / total_orders if total_orders > 0 else 0
        create_metric_display(items_per_order, "单均件数", None)

def calculate_comparison_period(filtered_data):
    """
    计算对比期数据用于增长率计算
    """
    if filtered_data.empty:
        return None
    
    # 获取当前数据的时间范围
    min_date = filtered_data['订单日期'].min()
    max_date = filtered_data['订单日期'].max()
    period_days = (max_date - min_date).days
    
    if period_days <= 0:
        return None
    
    # 计算对比期时间范围
    comparison_start = min_date - timedelta(days=period_days + 1)
    comparison_end = min_date - timedelta(days=1)
    
    # 获取对比期数据（使用相同的筛选条件，除了日期）
    comparison_mask = (
        (filtered_data['订单日期'] >= comparison_start) & 
        (filtered_data['订单日期'] <= comparison_end)
    )
    comparison_df = filtered_data[comparison_mask]
    
    if comparison_df.empty:
        return None
    
    return {
        'sales': comparison_df['销售金额'].sum(),
        'profit': comparison_df['利润'].sum(),
        'customers': comparison_df['客户数量'].sum()
    }

def display_time_trends(filtered_data):
    """
    显示时间趋势分析图表
    """
    st.subheader("时间趋势分析")
    
    # 使用标签页组织不同类型的趋势分析
    tab1, tab2, tab3 = st.tabs(["销售趋势", "客户趋势", "运营效率"])
    
    with tab1:
        display_sales_trends(filtered_data)
    
    with tab2:
        display_customer_trends(filtered_data)
    
    with tab3:
        display_operational_trends(filtered_data)

def display_sales_trends(filtered_data):
    """
    显示销售相关的时间趋势
    """
    col1, col2 = st.columns(2)
    
    with col1:
        sales_trend_chart = create_time_series_chart(
            filtered_data, '销售金额', '销售额每日趋势'
        )
        st.altair_chart(sales_trend_chart, use_container_width=True)
    
    with col2:
        profit_trend_chart = create_time_series_chart(
            filtered_data, '利润', '利润每日趋势'
        )
        st.altair_chart(profit_trend_chart, use_container_width=True)

def display_customer_trends(filtered_data):
    """
    显示客户相关的时间趋势
    """
    col1, col2 = st.columns(2)
    
    with col1:
        customer_trend_chart = create_time_series_chart(
            filtered_data, '客户数量', '客户数量趋势'
        )
        st.altair_chart(customer_trend_chart, use_container_width=True)
    
    with col2:
        avg_order_trend_chart = create_time_series_chart(
            filtered_data, '客单价', '客单价趋势'
        )
        st.altair_chart(avg_order_trend_chart, use_container_width=True)

def display_operational_trends(filtered_data):
    """
    显示运营效率相关的时间趋势
    """
    col1, col2 = st.columns(2)
    
    with col1:
        orders_trend_chart = create_time_series_chart(
            filtered_data, '订单数量', '订单数量趋势'
        )
        st.altair_chart(orders_trend_chart, use_container_width=True)
    
    with col2:
        margin_trend_data = filtered_data.groupby('订单日期').apply(
            lambda x: (x['利润'].sum() / x['销售金额'].sum()) * 100
        ).reset_index(name='毛利率')
        
        margin_trend_chart = create_time_series_chart(
            margin_trend_data.rename(columns={'毛利率': 'value'}), 'value', '毛利率趋势'
        )
        st.altair_chart(margin_trend_chart, use_container_width=True)

def display_quick_insights(filtered_data):
    """
    显示快速业务洞察
    """
    st.subheader("快速洞察")
    
    if not filtered_data.empty:
        # 计算关键业务洞察
        top_city = filtered_data.groupby('门店所在城市')['销售金额'].sum().idxmax()
        top_product = filtered_data.groupby('产品类别')['销售金额'].sum().idxmax()
        best_channel = filtered_data.groupby('渠道')['销售金额'].sum().idxmax()
        
        # 星期模式分析
        weekday_sales = filtered_data.groupby('星期')['销售金额'].sum()
        peak_day = weekday_sales.idxmax()
        low_day = weekday_sales.idxmin()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.success(f"""
            **表现最佳**
            - 城市: **{top_city}**
            - 产品: **{top_product}**
            - 渠道: **{best_channel}**
            """)
        
        with col2:
            st.info(f"""
            **时间模式**
            - 销售高峰: **{peak_day}**
            - 销售低谷: **{low_day}**
            - 数据期间: {len(filtered_data['订单日期'].dt.date.unique())} 天
            """)