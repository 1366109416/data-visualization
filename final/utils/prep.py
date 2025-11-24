# utils/prep.py
# 数据预处理模块 - 数据清洗、特征工程和数据准备

import pandas as pd
import numpy as np
from datetime import timedelta

def prepare_filtered_data(sales_data, selected_dates, selected_cities, selected_channels,
                         selected_genders, selected_ages, selected_categories):
    """
    根据筛选条件准备过滤后的数据
    """
    if sales_data.empty:
        return sales_data
    
    filtered_df = sales_data.copy()
    
    # 应用日期筛选
    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
        date_mask = (
            (filtered_df['订单日期'] >= pd.Timestamp(start_date)) & 
            (filtered_df['订单日期'] <= pd.Timestamp(end_date))
        )
        filtered_df = filtered_df[date_mask]
    
    # 应用维度筛选
    dimension_filters = []
    
    if selected_cities:
        dimension_filters.append(filtered_df['门店所在城市'].isin(selected_cities))
    
    if selected_channels:
        dimension_filters.append(filtered_df['渠道'].isin(selected_channels))
    
    if selected_genders:
        dimension_filters.append(filtered_df['性别群体'].isin(selected_genders))
    
    if selected_ages:
        dimension_filters.append(filtered_df['年龄群体'].isin(selected_ages))
    
    if selected_categories:
        dimension_filters.append(filtered_df['产品类别'].isin(selected_categories))
    
    # 应用所有维度筛选条件
    if dimension_filters:
        combined_filter = dimension_filters[0]
        for filter_condition in dimension_filters[1:]:
            combined_filter = combined_filter & filter_condition
        filtered_df = filtered_df[combined_filter]
    
    # 计算衍生指标
    filtered_df = calculate_derived_metrics(filtered_df)
    
    return filtered_df

def calculate_derived_metrics(df):
    """
    计算衍生业务指标
    """
    if df.empty:
        return df
    
    derived_df = df.copy()
    
    # 基础业务指标
    derived_df['客单价'] = derived_df['销售金额'] / derived_df['客户数量']
    derived_df['单均件数'] = derived_df['购买的产品数量'] / derived_df['订单数量']
    derived_df['毛利率'] = (derived_df['利润'] / derived_df['销售金额']) * 100
    
    # 处理除零情况
    derived_df['客单价'] = derived_df['客单价'].replace([np.inf, -np.inf], 0)
    derived_df['单均件数'] = derived_df['单均件数'].replace([np.inf, -np.inf], 0)
    derived_df['毛利率'] = derived_df['毛利率'].replace([np.inf, -np.inf], 0)
    
    # 填充NaN值
    derived_df['客单价'] = derived_df['客单价'].fillna(0)
    derived_df['单均件数'] = derived_df['单均件数'].fillna(0)
    derived_df['毛利率'] = derived_df['毛利率'].fillna(0)
    
    return derived_df

def create_aggregated_tables(df, aggregation_level='daily'):
    """
    创建聚合数据表用于可视化
    """
    if df.empty:
        return {}
    
    tables = {}
    
    # 按时间聚合
    if aggregation_level == 'daily':
        time_group = df.groupby('订单日期')
    elif aggregation_level == 'weekly':
        df['年份周数'] = df['订单日期'].dt.strftime('%Y-%U')
        time_group = df.groupby('年份周数')
    else:  # monthly
        df['年月'] = df['订单日期'].dt.to_period('M')
        time_group = df.groupby('年月')
    
    # 时间序列数据
    timeseries_data = time_group.agg({
        '销售金额': 'sum',
        '利润': 'sum',
        '客户数量': 'sum',
        '订单数量': 'sum',
        '购买的产品数量': 'sum'
    }).reset_index()
    
    tables['timeseries'] = timeseries_data
    
    # 按城市聚合
    city_data = df.groupby('门店所在城市').agg({
        '销售金额': 'sum',
        '利润': 'sum',
        '客户数量': 'sum',
        '订单数量': 'sum'
    }).reset_index()
    
    city_data['毛利率'] = (city_data['利润'] / city_data['销售金额'] * 100).round(2)
    tables['by_city'] = city_data
    
    # 按产品类别聚合
    category_data = df.groupby('产品类别').agg({
        '销售金额': 'sum',
        '利润': 'sum',
        '购买的产品数量': 'sum',
        '单价': 'mean'
    }).reset_index()
    
    category_data['毛利率'] = (category_data['利润'] / category_data['销售金额'] * 100).round(2)
    tables['by_category'] = category_data
    
    # 按渠道聚合
    channel_data = df.groupby('渠道').agg({
        '销售金额': 'sum',
        '利润': 'sum',
        '客户数量': 'sum',
        '客单价': 'mean'
    }).reset_index()
    
    tables['by_channel'] = channel_data
    
    return tables

def detect_data_anomalies(df):
    """
    检测数据异常值
    """
    anomalies = []
    
    # 检查负值
    numeric_columns = ['销售金额', '利润', '客户数量', '订单数量']
    for col in numeric_columns:
        if col in df.columns:
            negative_count = (df[col] < 0).sum()
            if negative_count > 0:
                anomalies.append(f"{col} 有 {negative_count} 个负值")
    
    # 检查异常大的值（超过3个标准差）
    for col in ['销售金额', '利润']:
        if col in df.columns:
            z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
            outlier_count = (z_scores > 3).sum()
            if outlier_count > 0:
                anomalies.append(f"{col} 有 {outlier_count} 个异常值")
    
    return anomalies

def prepare_export_data(df, include_derived_metrics=True):
    """
    准备导出数据
    """
    export_df = df.copy()
    
    if include_derived_metrics:
        export_df = calculate_derived_metrics(export_df)
    
    # 确保日期格式正确
    if '订单日期' in export_df.columns:
        export_df['订单日期'] = export_df['订单日期'].dt.strftime('%Y-%m-%d')
    
    return export_df