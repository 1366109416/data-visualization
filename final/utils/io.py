# utils/io.py
# 数据输入输出模块 - 数据加载、缓存和质量检查

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

@st.cache_data(show_spinner="加载销售数据中...")
def load_sales_data():
    """
    加载并缓存销售数据
    使用Streamlit缓存避免重复加载，提升性能
    """
    try:
        # 从data目录加载清洗后的销售数据
        sales_data = pd.read_csv("data/Uniqlo_sales_data_cleaned.csv")
        
        # 基本数据验证
        if sales_data.empty:
            st.error("加载的数据为空，请检查数据文件")
            return pd.DataFrame()
        
        # 数据预处理
        sales_data = basic_data_cleaning(sales_data)
        
        return sales_data
        
    except FileNotFoundError:
        st.error("错误：未找到数据文件 'data/Uniqlo_sales_data_cleaned.csv'")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"数据加载过程中出现错误: {str(e)}")
        return pd.DataFrame()

def basic_data_cleaning(df):
    """
    执行基本的数据清洗和格式转换
    """
    # 复制数据避免修改原始数据
    cleaned_df = df.copy()
    
    # 日期字段处理
    if '订单日期' in cleaned_df.columns:
        cleaned_df['订单日期'] = pd.to_datetime(cleaned_df['订单日期'], errors='coerce')
    
    # 数值字段处理 - 确保数值类型
    numeric_columns = ['客户数量', '销售金额', '订单数量', '购买的产品数量', '成本', '单价', '利润']
    for col in numeric_columns:
        if col in cleaned_df.columns:
            cleaned_df[col] = pd.to_numeric(cleaned_df[col], errors='coerce')
    
    # 文本字段处理 - 去除前后空格
    text_columns = ['门店所在城市', '渠道', '性别群体', '年龄群体', '产品类别', '星期']
    for col in text_columns:
        if col in cleaned_df.columns:
            cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
    
    return cleaned_df

def get_data_quality_report(df):
    """
    生成数据质量评估报告
    """
    if df.empty:
        return {
            '总记录数': 0,
            '数据时间范围': '无数据',
            '缺失值数量': 0,
            '重复记录数': 0,
            '覆盖城市数量': 0,
            '产品类别数量': 0,
            '完整性评分': 0,
            '准确性评分': 0,
            '时间跨度天数': 0
        }
    
    # 基本质量指标
    total_records = len(df)
    missing_values = df.isnull().sum().sum()
    duplicate_records = df.duplicated().sum()
    
    # 时间范围计算
    if '订单日期' in df.columns and not df['订单日期'].isnull().all():
        min_date = df['订单日期'].min()
        max_date = df['订单日期'].max()
        date_range_str = f"{min_date.strftime('%Y-%m-%d')} 至 {max_date.strftime('%Y-%m-%d')}"
        time_span_days = (max_date - min_date).days
    else:
        date_range_str = "未知"
        time_span_days = 0
    
    # 业务维度覆盖度
    cities_covered = df['门店所在城市'].nunique() if '门店所在城市' in df.columns else 0
    categories_covered = df['产品类别'].nunique() if '产品类别' in df.columns else 0
    
    # 质量评分计算
    completeness_score = max(0, 100 - (missing_values / total_records * 100)) if total_records > 0 else 0
    
    # 准确性评分（简化版本）
    accuracy_indicators = 0
    total_indicators = 0
    
    # 检查数值字段的合理性
    if '销售金额' in df.columns and '利润' in df.columns:
        total_indicators += 1
        valid_margin = ((df['利润'] <= df['销售金额']) | df['利润'].isnull()).all()
        if valid_margin:
            accuracy_indicators += 1
    
    if '单价' in df.columns:
        total_indicators += 1
        valid_price = (df['单价'] > 0).all()
        if valid_price:
            accuracy_indicators += 1
    
    accuracy_score = (accuracy_indicators / total_indicators * 100) if total_indicators > 0 else 100
    
    return {
        '总记录数': total_records,
        '数据时间范围': date_range_str,
        '缺失值数量': missing_values,
        '重复记录数': duplicate_records,
        '覆盖城市数量': cities_covered,
        '产品类别数量': categories_covered,
        '完整性评分': round(completeness_score, 1),
        '准确性评分': round(accuracy_score, 1),
        '时间跨度天数': time_span_days
    }

def save_analysis_results(results_data, filename_prefix="analysis"):
    """
    保存分析结果到文件（预留功能）
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/{filename_prefix}_{timestamp}.csv"
        
        # 确保输出目录存在
        import os
        os.makedirs("output", exist_ok=True)
        
        results_data.to_csv(filename, index=False)
        return True
    except Exception as e:
        st.error(f"保存分析结果时出错: {str(e)}")
        return False