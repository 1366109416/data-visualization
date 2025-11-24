# sections/intro.py
# 介绍页面模块 - 项目背景、数据说明和导航引导

import streamlit as st
import pandas as pd
import os
from utils.io import get_data_quality_report

def display_introduction(sales_data):
    """
    显示项目介绍和数据概览页面
    """
    st.header("项目介绍")
    
    # 项目背景
    st.subheader("项目背景")
    st.write("""
    本分析平台基于Uniqlo实际销售数据，旨在通过数据可视化技术揭示销售模式、
    客户行为特征和业务增长机会。
    **开发者:** Xiaoning Wang

    """)
    
    # 数据概览
    st.subheader("数据概览")
    if not sales_data.empty:
        display_data_overview(sales_data)
    
    # 使用指南
    st.subheader("使用指南")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("**数据筛选**\n\n使用侧边栏控件选择分析范围，包括时间、地域、渠道等维度")
    
    with col2:
        st.info("**指标探索**\n\n浏览KPI指标和趋势图表，了解业务整体表现")
    
    with col3:
        st.info("**深度分析**\n\n使用多维度分析功能探索具体业务问题")
    
    # 技术架构
    with st.expander("技术架构说明"):
        st.write("""
        - **前端框架**: Streamlit - 快速构建数据应用
        - **数据处理**: Pandas, NumPy - 高效数据计算
        - **可视化**: Altair, Plotly - 交互式图表
        - **缓存优化**: Streamlit caching - 提升性能
        - **模块化设计**: 可维护、可扩展的代码结构
        
        """)

def display_data_overview(sales_data):
    """
    显示数据概览信息
    """
    quality_report = get_data_quality_report(sales_data)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("数据记录数", f"{quality_report['总记录数']:,}")
    
    with col2:
        st.metric("时间范围", quality_report['数据时间范围'])
    
    with col3:
        st.metric("覆盖城市", quality_report['覆盖城市数量'])
    
    with col4:
        st.metric("产品类别", quality_report['产品类别数量'])
    
    # 数据样本展示
    st.subheader("数据样本")
    st.dataframe(sales_data.head(10), use_container_width=True)
    
    # 数据字典
    with st.expander("数据字段说明"):
        display_data_dictionary()

def display_data_dictionary():
    """
    显示数据字段字典
    """
    data_dict = {
        "字段名": ["商店ID", "门店所在城市", "渠道", "性别群体", "年龄群体", 
                 "产品类别", "客户数量", "销售金额", "订单数量", 
                 "购买的产品数量", "成本", "单价", "利润", "订单日期", "星期"],
        "说明": ["门店唯一标识", "门店所在城市名称", "销售渠道(线上/线下)", 
                "客户性别分类", "客户年龄段分组", "产品类别名称", 
                "交易客户数量", "销售总金额", "订单数量", 
                "销售商品总数量", "商品成本总额", "商品单价", "销售利润", 
                "订单发生日期", "星期几"],
        "类型": ["数值", "文本", "分类", "分类", "分类", 
               "分类", "数值", "数值", "数值", 
               "数值", "数值", "数值", "数值", "日期", "分类"]
    }
    
    st.table(data_dict)

def safe_load_image(image_path, alt_text, width=None, use_container_width=False):
    """
    安全加载图片，如果图片不存在则显示替代文本
    """
    try:
        if os.path.exists(image_path):
            if width:
                st.image(image_path, width=width)
            elif use_container_width:
                st.image(image_path, use_container_width=True)
            else:
                st.image(image_path)
        else:
            # 如果图片不存在，显示替代文本
            st.write(f"*[{alt_text}]*")
    except Exception as e:
        st.write(f"*[无法加载图片: {alt_text}]*")

def display_logos():
    """
    在主内容区域显示合作机构Logo
    """
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        safe_load_image("assets/WUT.png", "武汉理工大学 Logo", width=120)
    with col3:
        safe_load_image("assets/efrei.png", "EFREI Paris Logo", width=120)

def display_sidebar_logos():
    """
    在侧边栏显示合作机构Logo
    """
    col1, col2 = st.columns(2)
    with col1:
        safe_load_image("assets/WUT.png", "武汉理工大学", use_container_width=True)
    with col2:
        safe_load_image("assets/efrei.png", "EFREI Paris", use_container_width=True)