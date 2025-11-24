# app.py
# Uniqlo销售数据分析仪表板 - 主应用入口文件

import streamlit as st
import os
from utils.io import load_sales_data
from utils.prep import prepare_filtered_data
from utils.images import create_assets_directory, check_assets_exist
import sections.intro as intro_section
import sections.overview as overview_section
import sections.deep_dives as deep_dives_section
import sections.conclusions as conclusions_section

def initialize_application():
    """
    初始化应用程序设置
    """
    # 创建必要的目录
    create_assets_directory()
    
    # 检查资源文件
    missing_files = check_assets_exist()
    if missing_files:
        st.warning(f"以下图片文件缺失: {', '.join(missing_files)}")
        st.info("请在assets目录中放置相应的图片文件，或联系管理员")

def main():
    """
    主应用函数 - 协调各功能模块并管理应用状态
    """
    # 应用初始化
    initialize_application()
    
    # 应用配置
    st.set_page_config(
        page_title="Uniqlo销售数据分析平台",
        page_icon="👕",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 初始化会话状态
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False
    if 'sales_data' not in st.session_state:
        st.session_state.sales_data = None
    if 'filtered_data' not in st.session_state:
        st.session_state.filtered_data = None
    
    # 加载数据
    if not st.session_state.data_loaded:
        with st.spinner("正在加载销售数据，请稍候..."):
            sales_data = load_sales_data()
            if not sales_data.empty:
                st.session_state.sales_data = sales_data
                st.session_state.data_loaded = True
                st.session_state.filtered_data = sales_data.copy()
            else:
                st.error("数据加载失败，请检查数据文件")
                return
    
    # 应用标题和品牌展示
    st.title("Uniqlo销售数据分析平台")
    
    # Logo展示
    intro_section.display_logos()
    
    # 侧边栏导航和筛选
    current_section = create_sidebar_navigation()
    
    # 主内容区域 - 根据导航显示不同部分
    if current_section == "介绍":
        intro_section.display_introduction(st.session_state.sales_data)
    elif current_section == "概览分析":
        overview_section.display_overview(st.session_state.filtered_data)
    elif current_section == "深度分析":
        deep_dives_section.display_deep_dives(st.session_state.filtered_data)
    elif current_section == "结论总结":
        conclusions_section.display_conclusions(st.session_state.filtered_data)
    
    # 页脚信息
    display_footer()

def create_sidebar_navigation():
    """
    创建侧边栏导航和数据筛选面板
    """
    with st.sidebar:
        # 显示开发者信息
        st.markdown("---")
        st.markdown("### 开发者信息")
        st.markdown("**姓名:** Xiaoning Wang")
        st.markdown("**项目:** Uniqlo销售数据分析")
        st.markdown("---")
        
        
        st.header("导航菜单")
        
        # 页面导航
        selected_section = st.radio(
            "选择分析模块",
            ["介绍", "概览分析", "深度分析", "结论总结"],
            index=0
        )
        
        st.markdown("---")
        st.header("数据筛选面板")
        
        # 数据筛选控件
        if st.session_state.data_loaded:
            filtered_data = create_data_filters(st.session_state.sales_data)
            st.session_state.filtered_data = filtered_data
            
            # 显示筛选统计
            display_filter_stats(filtered_data)
        
        return selected_section

def create_data_filters(sales_data):
    """
    创建数据筛选控件并返回筛选后的数据
    """
    # 日期范围选择
    st.subheader("时间范围")
    min_date = sales_data['订单日期'].min()
    max_date = sales_data['订单日期'].max()
    selected_dates = st.date_input(
        "选择分析期间",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # 筛选
    st.subheader("筛选")
    
    selected_cities = st.multiselect(
        "门店城市",
        options=sorted(sales_data['门店所在城市'].unique()),
        default=sorted(sales_data['门店所在城市'].unique())
    )
    
    selected_channels = st.multiselect(
        "销售渠道",
        options=sorted(sales_data['渠道'].unique()),
        default=sorted(sales_data['渠道'].unique())
    )
    
    selected_genders = st.multiselect(
        "客户性别",
        options=sorted(sales_data['性别群体'].unique()),
        default=sorted(sales_data['性别群体'].unique())
    )
    
    selected_ages = st.multiselect(
        "年龄群体",
        options=sorted(sales_data['年龄群体'].unique()),
        default=sorted(sales_data['年龄群体'].unique())
    )
    
    selected_categories = st.multiselect(
        "产品类别",
        options=sorted(sales_data['产品类别'].unique()),
        default=sorted(sales_data['产品类别'].unique())
    )
    
    # 应用筛选条件
    filtered_data = prepare_filtered_data(
        sales_data, selected_dates, selected_cities, selected_channels,
        selected_genders, selected_ages, selected_categories
    )
    
    return filtered_data

def display_filter_stats(filtered_data):
    """
    显示当前筛选条件下的数据统计
    """
    if not filtered_data.empty:
        st.subheader("筛选统计")
        total_records = len(filtered_data)
        date_range = f"{filtered_data['订单日期'].min().strftime('%Y-%m-%d')} 至 {filtered_data['订单日期'].max().strftime('%Y-%m-%d')}"
        
        st.metric("数据记录数", f"{total_records:,}")
        st.metric("时间范围", date_range)
        
        if total_records == 0:
            st.warning("当前筛选条件无匹配数据")

def display_footer():
    """
    显示应用页脚信息
    """
    st.markdown("---")
    st.caption("Uniqlo销售数据分析平台 | 开发者: Xiaoning Wang")
# 应用启动
if __name__ == "__main__":
    main()