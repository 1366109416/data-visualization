# utils/viz.py
# 可视化模块 - 图表创建和样式统一管理

import streamlit as st
import altair as alt
import pandas as pd
import numpy as np

def create_time_series_chart(data_frame, metric_column, chart_title, group_column=None):
    """
    创建统一样式的时间序列图表
    """
    if data_frame.empty:
        return create_empty_chart("暂无数据")
    
    # 基础图表配置
    base_chart = alt.Chart(data_frame)
    
    if group_column:
        # 分组时间序列
        aggregated_data = data_frame.groupby(['订单日期', group_column])[metric_column].sum().reset_index()
        
        chart = base_chart.mark_line(point=True).encode(
            x=alt.X('订单日期:T', title='日期', axis=alt.Axis(format='%Y-%m-%d')),
            y=alt.Y(f'{metric_column}:Q', title=metric_column),
            color=alt.Color(f'{group_column}:N', 
                          legend=alt.Legend(title=group_column),
                          scale=alt.Scale(scheme='category10')),
            tooltip=['订单日期', group_column, alt.Tooltip(f'{metric_column}:Q', format=',.2f')]
        ).properties(
            title=chart_title,
            height=350,
            padding={"left": 50, "top": 30, "right": 30, "bottom": 50}
        ).configure_axis(
            grid=False
        ).configure_view(
            strokeWidth=0
        ).interactive()
    else:
        # 单一时间序列
        aggregated_data = data_frame.groupby('订单日期')[metric_column].sum().reset_index()
        
        chart = base_chart.mark_line(point=True, color='#1f77b4').encode(
            x=alt.X('订单日期:T', title='日期', axis=alt.Axis(format='%Y-%m-%d')),
            y=alt.Y(f'{metric_column}:Q', title=metric_column),
            tooltip=['订单日期', alt.Tooltip(f'{metric_column}:Q', format=',.2f')]
        ).properties(
            title=chart_title,
            height=350,
            padding={"left": 50, "top": 30, "right": 30, "bottom": 50}
        ).configure_axis(
            grid=False
        ).configure_view(
            strokeWidth=0
        ).interactive()
    
    return chart

def create_comparison_barchart(data_frame, category_column, value_column, chart_title, descending_sort=True):
    """
    创建统一样式的比较条形图
    """
    if data_frame.empty:
        return create_empty_chart("暂无数据")
    
    # 数据聚合
    aggregated_data = data_frame.groupby(category_column)[value_column].sum().reset_index()
    
    if descending_sort:
        aggregated_data = aggregated_data.sort_values(value_column, ascending=False)
    
    # 创建条形图
    chart = alt.Chart(aggregated_data).mark_bar().encode(
        x=alt.X(f'{category_column}:N', 
               sort='-y' if descending_sort else None,
               title=category_column,
               axis=alt.Axis(labelAngle=-45)),
        y=alt.Y(f'{value_column}:Q', title=value_column),
        color=alt.Color(f'{category_column}:N', 
                       legend=None,
                       scale=alt.Scale(scheme='tableau10')),
        tooltip=[category_column, alt.Tooltip(f'{value_column}:Q', format=',.2f')]
    ).properties(
        title=chart_title,
        height=350,
        padding={"left": 50, "top": 30, "right": 30, "bottom": 50}
    ).configure_axis(
        grid=False
    ).configure_view(
        strokeWidth=0
    )
    
    return chart

def create_metric_display(value, label, delta_value=None, format_type="standard"):
    """
    创建统一格式的指标显示
    """
    if format_type == "currency":
        formatted_value = f"¥{value:,.2f}"
        if delta_value is not None:
            formatted_delta = f"¥{delta_value:+,.2f}"
        else:
            formatted_delta = None
    elif format_type == "percentage":
        formatted_value = f"{value:.2f}%"
        if delta_value is not None:
            formatted_delta = f"{delta_value:+.2f}%"
        else:
            formatted_delta = None
    else:
        formatted_value = f"{value:,.0f}"
        if delta_value is not None:
            formatted_delta = f"{delta_value:+,.0f}"
        else:
            formatted_delta = None
    
    # 使用Streamlit的metric组件显示指标
    if delta_value is not None:
        st.metric(label=label, value=formatted_value, delta=formatted_delta)
    else:
        st.metric(label=label, value=formatted_value)

def create_profitability_chart(profitability_data, dimension):
    """
    创建盈利能力分析图表
    """
    if profitability_data.empty:
        return create_empty_chart("暂无数据")
    
    chart = alt.Chart(profitability_data).mark_bar().encode(
        x=alt.X(f'{dimension}:N', 
               sort='-y',
               title=dimension,
               axis=alt.Axis(labelAngle=-45)),
        y=alt.Y('毛利率:Q', title='毛利率(%)'),
        color=alt.Color(f'{dimension}:N', 
                       legend=None,
                       scale=alt.Scale(scheme='redyellowgreen', domainMid=0)),
        tooltip=[dimension, alt.Tooltip('毛利率:Q', format='.2f')]
    ).properties(
        title=f'各{dimension}毛利率对比',
        height=350,
        padding={"left": 50, "top": 30, "right": 30, "bottom": 50}
    ).configure_axis(
        grid=False
    ).configure_view(
        strokeWidth=0
    )
    
    return chart

def create_empty_chart(message="暂无数据"):
    """
    创建空数据状态下的占位图表
    """
    empty_df = pd.DataFrame({'message': [message]})
    
    chart = alt.Chart(empty_df).mark_text(
        size=20,
        color='gray'
    ).encode(
        text='message:N'
    ).properties(
        height=350,
        width=600
    )
    
    return chart

def apply_chart_theme(chart):
    """
    应用统一的图表主题样式
    """
    return chart.configure(
        background='white'
    ).configure_axis(
        gridColor='#e6e6e6',
        gridOpacity=0.7,
        domainColor='#666666',
        tickColor='#666666',
        labelColor='#333333',
        titleColor='#333333'
    ).configure_title(
        color='#333333',
        fontSize=16,
        fontWeight='bold'
    ).configure_legend(
        titleColor='#333333',
        labelColor='#333333'
    )

def create_weekday_pattern_chart(data_frame):
    """
    创建星期销售模式图表
    """
    if data_frame.empty:
        return create_empty_chart("暂无数据")
    
    # 定义正确的星期顺序
    weekday_order = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
    
    # 按星期聚合数据
    weekday_data = data_frame.groupby('星期')['销售金额'].sum().reindex(weekday_order).reset_index()
    
    chart = alt.Chart(weekday_data).mark_bar().encode(
        x=alt.X('星期:N', 
               sort=weekday_order,
               title='星期',
               axis=alt.Axis(labelAngle=0)),
        y=alt.Y('销售金额:Q', title='销售金额'),
        color=alt.Color('星期:N', 
                       legend=None,
                       scale=alt.Scale(scheme='blues')),
        tooltip=['星期', alt.Tooltip('销售金额:Q', format=',.2f')]
    ).properties(
        title='星期销售金额分布模式',
        height=350,
        padding={"left": 50, "top": 30, "right": 30, "bottom": 50}
    ).configure_axis(
        grid=False
    ).configure_view(
        strokeWidth=0
    )
    
    return chart