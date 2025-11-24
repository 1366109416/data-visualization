# sections/deep_dives.py
# 深度分析模块 - 多维度对比和深入探索

import streamlit as st
import pandas as pd
import altair as alt
import plotly.express as px
from utils.viz import create_comparison_barchart

def display_deep_dives(filtered_data):
    """
    显示深度分析页面 - 多维度对比和深入探索
    """
    st.header("多维度深度分析")
    
    if filtered_data.empty:
        st.warning("当前筛选条件下无可用数据")
        return
    
    # 主要分析指标选择
    primary_metric = st.selectbox(
        "选择主要分析指标",
        options=['销售金额', '利润', '客户数量', '订单数量', '购买的产品数量'],
        index=0,
        key="deep_dive_metric"
    )
    
    # 多维度分析标签页
    analysis_tabs = st.tabs([
        "地理分析", 
        "客户分析", 
        "产品分析", 
        "渠道分析",
        "交叉分析"
    ])
    
    with analysis_tabs[0]:
        display_geographic_analysis(filtered_data, primary_metric)
    
    with analysis_tabs[1]:
        display_customer_analysis(filtered_data, primary_metric)
    
    with analysis_tabs[2]:
        display_product_analysis(filtered_data, primary_metric)
    
    with analysis_tabs[3]:
        display_channel_analysis(filtered_data, primary_metric)
    
    with analysis_tabs[4]:
        display_cross_analysis(filtered_data)

def display_geographic_analysis(filtered_data, primary_metric):
    """
    显示地理维度分析
    """
    st.subheader("地理分布分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 城市销售排名
        city_chart = create_comparison_barchart(
            filtered_data, '门店所在城市', primary_metric,
            f'各城市{primary_metric}排名'
        )
        st.altair_chart(city_chart, use_container_width=True)
    
    with col2:
        # 城市盈利能力分析
        city_profitability = calculate_profitability_by_dimension(filtered_data, '门店所在城市')
        profitability_chart = create_profitability_chart(city_profitability, '门店所在城市')
        st.altair_chart(profitability_chart, use_container_width=True)
    
    # 城市详细分析
    with st.expander("城市详细分析"):
        display_city_detailed_analysis(filtered_data)

def display_customer_analysis(filtered_data, primary_metric):
    """
    显示客户维度分析
    """
    st.subheader("客户群体分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 性别群体分析
        gender_chart = create_comparison_barchart(
            filtered_data, '性别群体', primary_metric,
            f'性别群体{primary_metric}分布'
        )
        st.altair_chart(gender_chart, use_container_width=True)
    
    with col2:
        # 年龄群体分析
        age_chart = create_comparison_barchart(
            filtered_data, '年龄群体', primary_metric,
            f'年龄群体{primary_metric}分布'
        )
        st.altair_chart(age_chart, use_container_width=True)
    
    # 客户价值分析
    st.subheader("客户价值分析")
    display_customer_value_analysis(filtered_data)

def display_product_analysis(filtered_data, primary_metric):
    """
    显示产品维度分析
    """
    st.subheader("产品类别分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 产品类别销售分布
        product_chart = create_comparison_barchart(
            filtered_data, '产品类别', primary_metric,
            f'产品类别{primary_metric}分布'
        )
        st.altair_chart(product_chart, use_container_width=True)
    
    with col2:
        # 产品盈利能力分析
        product_profitability = calculate_profitability_by_dimension(filtered_data, '产品类别')
        product_profit_chart = create_profitability_chart(product_profitability, '产品类别')
        st.altair_chart(product_profit_chart, use_container_width=True)
    
    # 产品组合分析
    with st.expander("产品组合分析"):
        display_product_portfolio_analysis(filtered_data)

def display_channel_analysis(filtered_data, primary_metric):
    """
    显示渠道维度分析
    """
    st.subheader("销售渠道分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 渠道销售分布
        channel_chart = create_comparison_barchart(
            filtered_data, '渠道', primary_metric,
            f'销售渠道{primary_metric}分布'
        )
        st.altair_chart(channel_chart, use_container_width=True)
    
    with col2:
        # 渠道客户特征
        display_channel_customer_profile(filtered_data)
    
    # 渠道效率分析
    st.subheader("渠道效率分析")
    display_channel_efficiency_analysis(filtered_data)

def display_cross_analysis(filtered_data):
    """
    显示交叉维度分析
    """
    st.subheader("交叉维度分析")
    
    # 渠道-产品交叉分析
    st.write("渠道与产品类别关联分析")
    channel_product_pivot = pd.crosstab(
        filtered_data['渠道'],
        filtered_data['产品类别'],
        values=filtered_data['销售金额'],
        aggfunc='sum'
    ).fillna(0)
    
    st.dataframe(channel_product_pivot.style.format("{:,.0f}"), use_container_width=True)
    
    # 客户群体-产品偏好
    st.write("客户群体产品偏好分析")
    display_customer_product_preference(filtered_data)

def calculate_profitability_by_dimension(filtered_data, dimension):
    """
    计算指定维度的盈利能力指标
    """
    profitability_data = filtered_data.groupby(dimension).apply(
        lambda x: (x['利润'].sum() / x['销售金额'].sum()) * 100
    ).reset_index(name='毛利率')
    
    return profitability_data.sort_values('毛利率', ascending=False)

def create_profitability_chart(profitability_data, dimension):
    """
    创建盈利能力图表
    """
    chart = alt.Chart(profitability_data).mark_bar().encode(
        x=alt.X(f'{dimension}:N', sort='-y', title=dimension),
        y=alt.Y('毛利率:Q', title='毛利率(%)'),
        color=alt.Color(f'{dimension}:N', legend=None),
        tooltip=[dimension, alt.Tooltip('毛利率:Q', format='.2f')]
    ).properties(
        title=f'各{dimension}毛利率对比',
        height=350
    )
    
    return chart

def display_city_detailed_analysis(filtered_data):
    """
    显示城市详细分析
    """
    city_metrics = filtered_data.groupby('门店所在城市').agg({
        '销售金额': 'sum',
        '利润': 'sum',
        '客户数量': 'sum',
        '订单数量': 'sum',
        '客单价': 'mean'
    }).round(2)
    
    city_metrics['毛利率'] = (city_metrics['利润'] / city_metrics['销售金额'] * 100).round(2)
    
    st.dataframe(city_metrics, use_container_width=True)

def display_customer_value_analysis(filtered_data):
    """
    显示客户价值分析
    """
    customer_value_data = filtered_data.groupby(['性别群体', '年龄群体']).agg({
        '客单价': 'mean',
        '单均件数': 'mean',
        '客户数量': 'sum'
    }).reset_index()
    
    # 创建客户价值热力图
    heatmap_data = customer_value_data.pivot_table(
        index='年龄群体', 
        columns='性别群体', 
        values='客单价'
    ).fillna(0)
    
    fig = px.imshow(
        heatmap_data,
        title="客单价热力图 - 年龄 vs 性别",
        color_continuous_scale='Blues'
    )
    st.plotly_chart(fig, use_container_width=True)

def display_product_portfolio_analysis(filtered_data):
    """
    显示产品组合分析
    """
    product_performance = filtered_data.groupby('产品类别').agg({
        '销售金额': 'sum',
        '利润': 'sum',
        '购买的产品数量': 'sum',
        '单价': 'mean'
    })
    
    product_performance['毛利率'] = (product_performance['利润'] / product_performance['销售金额'] * 100)
    product_performance['销售额占比'] = (product_performance['销售金额'] / product_performance['销售金额'].sum() * 100)
    
    st.dataframe(product_performance.round(2), use_container_width=True)

def display_channel_customer_profile(filtered_data):
    """
    显示渠道客户特征
    """
    channel_profile = filtered_data.groupby('渠道').agg({
        '客单价': 'mean',
        '单均件数': 'mean',
        '客户数量': 'sum'
    }).reset_index()
    
    profile_chart = alt.Chart(channel_profile).mark_bar().encode(
        x='渠道:N',
        y='客单价:Q',
        color='渠道:N',
        tooltip=['渠道', '客单价', '单均件数', '客户数量']
    ).properties(height=300)
    
    st.altair_chart(profile_chart, use_container_width=True)

def display_channel_efficiency_analysis(filtered_data):
    """
    显示渠道效率分析
    """
    channel_efficiency = filtered_data.groupby('渠道').apply(
        lambda x: pd.Series({
            '平均订单价值': x['销售金额'].sum() / x['订单数量'].sum(),
            '获客效率': x['销售金额'].sum() / x['客户数量'].sum(),
            '订单转化率': x['订单数量'].sum() / x['客户数量'].sum() if x['客户数量'].sum() > 0 else 0
        })
    ).reset_index()
    
    st.dataframe(channel_efficiency.round(2), use_container_width=True)

def display_customer_product_preference(filtered_data):
    """
    显示客户产品偏好分析
    """
    preference_data = filtered_data.groupby(['性别群体', '年龄群体', '产品类别']).agg({
        '销售金额': 'sum',
        '购买的产品数量': 'sum'
    }).reset_index()
    
    # 使用并行类别图展示复杂关系
    fig = px.parallel_categories(
        preference_data,
        dimensions=['性别群体', '年龄群体', '产品类别'],
        color='销售金额',
        color_continuous_scale='Viridis',
        title="客户群体产品偏好分析"
    )
    st.plotly_chart(fig, use_container_width=True)