# uniqlo_sales_dashboard.py
# Uniqlo销售数据分析仪表板 - 基于Streamlit的可视化应用

import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
import plotly.express as px
from datetime import datetime, timedelta
import os

# -----------------------------
# 页面配置和初始化设置
# -----------------------------
st.set_page_config(
    page_title="Uniqlo销售数据分析平台", 
    page_icon="👕", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# 数据加载和缓存函数
# -----------------------------
@st.cache_data(show_spinner="正在加载销售数据...")
def load_sales_data():
    """
    加载并预处理Uniqlo销售数据
    使用缓存提高应用性能，避免重复加载
    """
    try:
        # 加载清洗后的销售数据CSV文件
        sales_df = pd.read_csv("Uniqlo_sales_data_cleaned.csv")
        
        # 数据预处理和特征工程
        # 转换日期格式，便于时间序列分析
        sales_df['订单日期'] = pd.to_datetime(sales_df['订单日期'])
        
        # 创建时间维度字段，支持不同粒度的时间分析
        sales_df['年份'] = sales_df['订单日期'].dt.year
        sales_df['月份'] = sales_df['订单日期'].dt.month
        sales_df['季度'] = sales_df['订单日期'].dt.quarter
        sales_df['星期数字'] = sales_df['订单日期'].dt.dayofweek
        
        # 计算业务关键指标
        # 客单价：平均每个客户消费金额，反映客户价值
        sales_df['客单价'] = sales_df['销售金额'] / sales_df['客户数量']
        # 单均件数：平均每个订单购买的商品数量，反映购买行为
        sales_df['单均件数'] = sales_df['购买的产品数量'] / sales_df['订单数量']
        # 毛利率：利润占销售额的比例，反映盈利能力
        sales_df['毛利率'] = (sales_df['利润'] / sales_df['销售金额']) * 100
        
        return sales_df
        
    except FileNotFoundError:
        st.error("错误：未找到数据文件 'Uniqlo_sales_data_cleaned.csv'")
        return pd.DataFrame()
    except Exception as load_error:
        st.error(f"数据加载过程中出现错误: {str(load_error)}")
        return pd.DataFrame()

# -----------------------------
# 可视化图表创建函数
# -----------------------------
def create_time_series_chart(data_frame, metric_column, chart_title, group_column=None):
    """
    创建时间序列趋势图表
    用于展示指标随时间的变化趋势
    
    参数:
        data_frame: 输入数据框
        metric_column: 要展示的数值指标列名
        chart_title: 图表标题
        group_column: 分组列名，用于多系列对比
    """
    if group_column:
        # 分组时间序列：展示不同类别的趋势对比
        aggregated_data = data_frame.groupby(['订单日期', group_column])[metric_column].sum().reset_index()
        time_chart = alt.Chart(aggregated_data).mark_line(point=True).encode(
            x=alt.X('订单日期:T', title='日期'),  # 时间轴
            y=alt.Y(f'{metric_column}:Q', title=metric_column),  # 数值轴
            color=alt.Color(f'{group_column}:N', legend=alt.Legend(title=group_column)),  # 颜色分组
            tooltip=['订单日期', group_column, alt.Tooltip(f'{metric_column}:Q', format=',.2f')]
        ).properties(
            title=chart_title,
            height=350
        ).interactive()
    else:
        # 单一时间序列：展示总体趋势
        aggregated_data = data_frame.groupby('订单日期')[metric_column].sum().reset_index()
        time_chart = alt.Chart(aggregated_data).mark_line(point=True).encode(
            x=alt.X('订单日期:T', title='日期'),
            y=alt.Y(f'{metric_column}:Q', title=metric_column),
            tooltip=['订单日期', alt.Tooltip(f'{metric_column}:Q', format=',.2f')]
        ).properties(
            title=chart_title,
            height=350
        ).interactive()
    
    return time_chart

def create_comparison_barchart(data_frame, category_column, value_column, chart_title, descending_sort=True):
    """
    创建比较条形图
    用于不同类别间的指标对比分析
    
    参数:
        data_frame: 输入数据框
        category_column: 类别列名
        value_column: 数值列名
        chart_title: 图表标题
        descending_sort: 是否按数值降序排列
    """
    # 按类别聚合数据
    aggregated_data = data_frame.groupby(category_column)[value_column].sum().reset_index()
    
    # 根据排序要求处理数据
    if descending_sort:
        aggregated_data = aggregated_data.sort_values(value_column, ascending=False)
    
    # 创建条形图
    bar_chart = alt.Chart(aggregated_data).mark_bar().encode(
        x=alt.X(f'{category_column}:N', 
               sort='-y' if descending_sort else None,
               title=category_column),
        y=alt.Y(f'{value_column}:Q', title=value_column),
        color=alt.Color(f'{category_column}:N', legend=None),  # 移除图例避免重复
        tooltip=[category_column, alt.Tooltip(f'{value_column}:Q', format=',.2f')]
    ).properties(
        title=chart_title,
        height=350
    )
    
    return bar_chart

def create_metric_display(value, label, delta_value=None, format_type="standard"):
    """
    创建指标显示组件
    用于展示关键业务指标的当前值和变化情况
    
    参数:
        value: 指标数值
        label: 指标标签
        delta_value: 变化值，用于显示增长/下降
        format_type: 数值格式化类型
    """
    if format_type == "currency":
        formatted_value = f"¥{value:,.2f}"
        if delta_value:
            formatted_delta = f"¥{delta_value:+,.2f}"
        else:
            formatted_delta = None
    elif format_type == "percentage":
        formatted_value = f"{value:.2f}%"
        if delta_value:
            formatted_delta = f"{delta_value:+.2f}%"
        else:
            formatted_delta = None
    else:
        formatted_value = f"{value:,.0f}"
        if delta_value:
            formatted_delta = f"{delta_value:+,.0f}"
        else:
            formatted_delta = None
    
    # 使用Streamlit的metric组件显示指标
    if delta_value is not None:
        st.metric(label=label, value=formatted_value, delta=formatted_delta)
    else:
        st.metric(label=label, value=formatted_value)

# -----------------------------
# 数据质量检查函数
# -----------------------------
def generate_data_quality_report(input_dataframe):
    """
    生成数据质量报告
    评估数据的完整性、准确性和一致性
    """
    quality_metrics = {
        "总记录数": len(input_dataframe),
        "数据时间范围": f"{input_dataframe['订单日期'].min().strftime('%Y-%m-%d')} 至 {input_dataframe['订单日期'].max().strftime('%Y-%m-%d')}",
        "缺失值数量": input_dataframe.isnull().sum().sum(),
        "重复记录数": input_dataframe.duplicated().sum(),
        "覆盖城市数量": input_dataframe['门店所在城市'].nunique(),
        "产品类别数量": input_dataframe['产品类别'].nunique()
    }
    return quality_metrics

# -----------------------------
# 主应用函数
# -----------------------------
def main():
    """
    主应用函数 - 构建完整的销售数据分析仪表板
    """
    
    # 页面标题和品牌展示
    st.title("Uniqlo销售数据分析平台")
    
    # 添加机构Logo
    logo_col1, logo_col2, logo_col3 = st.columns([1, 2, 1])
    with logo_col1:
        # 检查Logo文件是否存在并显示
        if os.path.exists("D:\datav\StreamlitApp25_4320251008_Xiaoning Wang_WUT/WUT.png"):
            st.image("D:\datav\StreamlitApp25_4320251008_Xiaoning Wang_WUT/WUT.png", width=100)
        else:
            st.warning("WUT Logo文件未找到")
    with logo_col3:
        if os.path.exists("D:\datav\StreamlitApp25_4320251008_Xiaoning Wang_WUT/efrei.png"):
            st.image("D:\datav\StreamlitApp25_4320251008_Xiaoning Wang_WUT/efrei.png", width=100)
        else:
            st.warning("EFREI Logo文件未找到")
    
    st.caption("基于Streamlit构建的零售销售数据分析解决方案 - 探索Uniqlo各门店销售表现、客户行为模式和产品业绩")
    
    # 加载销售数据
    sales_data = load_sales_data()
    
    # 数据加载验证
    if sales_data.empty:
        st.error("数据加载失败，无法继续进行分析。请检查数据文件是否存在且格式正确。")
        return

    # -----------------------------
    # 侧边栏 - 数据筛选和控制面板
    # -----------------------------
    with st.sidebar:
        st.header("数据筛选面板")
        
        # 机构Logo在侧边栏的展示
        logo_col_sidebar1, logo_col_sidebar2 = st.columns(2)
        with logo_col_sidebar1:
            if os.path.exists("assets/WUT.png"):
                st.image("assets/WUT.png", use_column_width=True)
        with logo_col_sidebar2:
            if os.path.exists("assets/efrei.png"):
                st.image("assets/efrei.png", use_column_width=True)
        
        st.markdown("---")
        
        # 日期范围选择器
        st.subheader("时间范围筛选")
        min_data_date = sales_data['订单日期'].min()
        max_data_date = sales_data['订单日期'].max()
        selected_date_range = st.date_input(
            "选择分析日期区间",
            value=(min_data_date, max_data_date),
            min_value=min_data_date,
            max_value=max_data_date,
            help="选择您要分析的时间范围"
        )
        
        # 多维度数据筛选器
        st.subheader("维度筛选")
        
        # 城市选择器
        selected_cities = st.multiselect(
            "门店城市选择",
            options=sorted(sales_data['门店所在城市'].unique()),
            default=sorted(sales_data['门店所在城市'].unique()),
            help="选择要分析的城市，默认包含所有城市"
        )
        
        # 销售渠道选择器
        selected_channels = st.multiselect(
            "销售渠道选择",
            options=sorted(sales_data['渠道'].unique()),
            default=sorted(sales_data['渠道'].unique()),
            help="选择要分析的销售渠道"
        )
        
        # 客户性别选择器
        selected_genders = st.multiselect(
            "客户性别群体",
            options=sorted(sales_data['性别群体'].unique()),
            default=sorted(sales_data['性别群体'].unique()),
            help="选择要分析的客户性别群体"
        )
        
        # 客户年龄段选择器
        selected_age_groups = st.multiselect(
            "客户年龄段",
            options=sorted(sales_data['年龄群体'].unique()),
            default=sorted(sales_data['年龄群体'].unique()),
            help="选择要分析的客户年龄段"
        )
        
        # 产品类别选择器
        selected_categories = st.multiselect(
            "产品类别筛选",
            options=sorted(sales_data['产品类别'].unique()),
            default=sorted(sales_data['产品类别'].unique()),
            help="选择要分析的产品类别"
        )
        
        # 核心指标选择器
        st.subheader("分析指标设置")
        primary_analysis_metric = st.selectbox(
            "主要分析指标",
            options=['销售金额', '利润', '客户数量', '订单数量', '购买的产品数量'],
            index=0,
            help="选择作为主要分析基准的业务指标"
        )
    
    # -----------------------------
    # 数据筛选处理
    # -----------------------------
    # 应用用户选择的筛选条件
    if len(selected_date_range) == 2:
        start_date_filter, end_date_filter = selected_date_range
        filtered_sales_data = sales_data[
            (sales_data['订单日期'] >= pd.Timestamp(start_date_filter)) & 
            (sales_data['订单日期'] <= pd.Timestamp(end_date_filter)) &
            (sales_data['门店所在城市'].isin(selected_cities)) &
            (sales_data['渠道'].isin(selected_channels)) &
            (sales_data['性别群体'].isin(selected_genders)) &
            (sales_data['年龄群体'].isin(selected_age_groups)) &
            (sales_data['产品类别'].isin(selected_categories))
        ]
    else:
        # 如果日期范围选择不完整，使用完整数据集
        filtered_sales_data = sales_data.copy()
        st.warning("日期范围选择不完整，将显示全部数据")
    
    # 检查筛选后数据是否为空
    if filtered_sales_data.empty:
        st.warning("当前筛选条件无匹配数据，请调整筛选条件")
        return
    
    # -----------------------------
    # 关键绩效指标(KPI)展示区域
    # -----------------------------
    st.header("核心业务指标概览")
    
    # 计算对比期数据（用于计算同比增长）
    if len(selected_date_range) == 2:
        start_date, end_date = selected_date_range
        analysis_period_days = (end_date - start_date).days
        comparison_start_date = start_date - timedelta(days=analysis_period_days)
        comparison_end_date = start_date - timedelta(days=1)
        
        # 获取对比期数据（使用相同的筛选条件）
        comparison_period_data = sales_data[
            (sales_data['订单日期'] >= pd.Timestamp(comparison_start_date)) & 
            (sales_data['订单日期'] <= pd.Timestamp(comparison_end_date)) &
            (sales_data['门店所在城市'].isin(selected_cities)) &
            (sales_data['渠道'].isin(selected_channels)) &
            (sales_data['性别群体'].isin(selected_genders)) &
            (sales_data['年龄群体'].isin(selected_age_groups)) &
            (sales_data['产品类别'].isin(selected_categories))
        ]
        
        # 计算当前期和对比期指标
        current_period_sales = filtered_sales_data['销售金额'].sum()
        comparison_period_sales = comparison_period_data['销售金额'].sum()
        sales_growth = current_period_sales - comparison_period_sales
        
        current_period_profit = filtered_sales_data['利润'].sum()
        comparison_period_profit = comparison_period_data['利润'].sum()
        profit_growth = current_period_profit - comparison_period_profit
        
        current_period_customers = filtered_sales_data['客户数量'].sum()
        comparison_period_customers = comparison_period_data['客户数量'].sum()
        customers_growth = current_period_customers - comparison_period_customers
    else:
        # 如果没有选择完整日期范围，只显示当前值
        current_period_sales = filtered_sales_data['销售金额'].sum()
        current_period_profit = filtered_sales_data['利润'].sum()
        current_period_customers = filtered_sales_data['客户数量'].sum()
        sales_growth = profit_growth = customers_growth = None
    
    # 创建KPI指标卡片布局
    kpi_column1, kpi_column2, kpi_column3, kpi_column4 = st.columns(4)
    
    with kpi_column1:
        create_metric_display(current_period_sales, "销售总额", sales_growth, "currency")
    
    with kpi_column2:
        create_metric_display(current_period_profit, "利润总额", profit_growth, "currency")
    
    with kpi_column3:
        create_metric_display(current_period_customers, "客户总数", customers_growth)
    
    with kpi_column4:
        average_order_value = filtered_sales_data['客单价'].mean()
        create_metric_display(average_order_value, "平均客单价", None, "currency")
    
    # 添加指标解释说明
    with st.expander("指标说明"):
        st.write("""
        - **销售总额**: 选定期间内所有销售订单的总金额
        - **利润总额**: 销售总额扣除成本后的总利润
        - **客户总数**: 选定期间内唯一客户数量总和
        - **平均客单价**: 每个客户平均消费金额，反映客户价值水平
        - **变化值**: 与上一相同长度时间段相比的绝对变化量
        """)
    
    # -----------------------------
    # 时间趋势分析模块
    # -----------------------------
    st.header("时间趋势分析")
    
    # 使用标签页组织不同类型的时间趋势分析
    time_analysis_tab1, time_analysis_tab2, time_analysis_tab3 = st.tabs(["销售业绩趋势", "客户行为趋势", "产品表现趋势"])
    
    with time_analysis_tab1:
        st.subheader("销售业绩时间趋势")
        sales_trend_col1, sales_trend_col2 = st.columns(2)
        
        with sales_trend_col1:
            # 销售额时间趋势图表
            sales_trend_chart = create_time_series_chart(
                filtered_sales_data, '销售金额', '销售额每日趋势'
            )
            st.altair_chart(sales_trend_chart, use_container_width=True)
        
        with sales_trend_col2:
            # 利润时间趋势图表
            profit_trend_chart = create_time_series_chart(
                filtered_sales_data, '利润', '利润每日趋势'
            )
            st.altair_chart(profit_trend_chart, use_container_width=True)
    
    with time_analysis_tab2:
        st.subheader("客户行为时间趋势")
        customer_trend_col1, customer_trend_col2 = st.columns(2)
        
        with customer_trend_col1:
            # 客户数量时间趋势
            customers_trend_chart = create_time_series_chart(
                filtered_sales_data, '客户数量', '每日客户数量趋势'
            )
            st.altair_chart(customers_trend_chart, use_container_width=True)
        
        with customer_trend_col2:
            # 客单价时间趋势
            avg_order_trend_chart = create_time_series_chart(
                filtered_sales_data, '客单价', '每日客单价趋势'
            )
            st.altair_chart(avg_order_trend_chart, use_container_width=True)
    
    with time_analysis_tab3:
        st.subheader("产品表现时间趋势")
        product_trend_col1, product_trend_col2 = st.columns(2)
        
        with product_trend_col1:
            # 按产品类别的销售趋势对比
            product_category_trend_chart = create_time_series_chart(
                filtered_sales_data, '销售金额', '各产品类别销售趋势对比', '产品类别'
            )
            st.altair_chart(product_category_trend_chart, use_container_width=True)
        
        with product_trend_col2:
            # 订单数量时间趋势
            orders_trend_chart = create_time_series_chart(
                filtered_sales_data, '订单数量', '每日订单数量趋势'
            )
            st.altair_chart(orders_trend_chart, use_container_width=True)
    
    # -----------------------------
    # 多维度对比分析模块
    # -----------------------------
    st.header("多维度业务分析")
    
    # 使用标签页组织不同维度的分析
    dimension_analysis_tabs = st.tabs(["地理分布分析", "客户群体分析", "产品类别分析", "销售渠道分析"])
    
    with dimension_analysis_tabs[0]:
        st.subheader("地理维度分析")
        geography_col1, geography_col2 = st.columns(2)
        
        with geography_col1:
            # 各城市主要指标排名
            city_performance_chart = create_comparison_barchart(
                filtered_sales_data, '门店所在城市', primary_analysis_metric, 
                f'各城市{primary_analysis_metric}表现排名'
            )
            st.altair_chart(city_performance_chart, use_container_width=True)
        
        with geography_col2:
            # 各城市毛利率分析
            city_profitability_data = filtered_sales_data.groupby('门店所在城市').apply(
                lambda group_data: (group_data['利润'].sum() / group_data['销售金额'].sum()) * 100
            ).reset_index(name='毛利率百分比')
            city_profitability_data = city_profitability_data.sort_values('毛利率百分比', ascending=False)
            
            city_profitability_chart = alt.Chart(city_profitability_data).mark_bar().encode(
                x=alt.X('门店所在城市:N', sort='-y', title='城市'),
                y=alt.Y('毛利率百分比:Q', title='毛利率(%)'),
                color=alt.Color('门店所在城市:N', legend=None),
                tooltip=['门店所在城市', alt.Tooltip('毛利率百分比:Q', format='.2f')]
            ).properties(
                title='各城市毛利率对比分析',
                height=350
            )
            st.altair_chart(city_profitability_chart, use_container_width=True)
    
    with dimension_analysis_tabs[1]:
        st.subheader("客户群体分析")
        customer_col1, customer_col2 = st.columns(2)
        
        with customer_col1:
            # 性别群体分析
            gender_analysis_chart = create_comparison_barchart(
                filtered_sales_data, '性别群体', primary_analysis_metric, 
                f'不同性别群体{primary_analysis_metric}分布'
            )
            st.altair_chart(gender_analysis_chart, use_container_width=True)
        
        with customer_col2:
            # 年龄群体分析
            age_group_analysis_chart = create_comparison_barchart(
                filtered_sales_data, '年龄群体', primary_analysis_metric, 
                f'不同年龄群体{primary_analysis_metric}分布'
            )
            st.altair_chart(age_group_analysis_chart, use_container_width=True)
    
    with dimension_analysis_tabs[2]:
        st.subheader("产品类别分析")
        product_col1, product_col2 = st.columns(2)
        
        with product_col1:
            # 产品类别销售分布
            product_category_chart = create_comparison_barchart(
                filtered_sales_data, '产品类别', primary_analysis_metric, 
                f'各产品类别{primary_analysis_metric}分布'
            )
            st.altair_chart(product_category_chart, use_container_width=True)
        
        with product_col2:
            # 产品类别利润率分析
            product_profitability_data = filtered_sales_data.groupby('产品类别').apply(
                lambda group_data: (group_data['利润'].sum() / group_data['销售金额'].sum()) * 100
            ).reset_index(name='毛利率百分比')
            product_profitability_data = product_profitability_data.sort_values('毛利率百分比', ascending=False)
            
            product_profitability_chart = alt.Chart(product_profitability_data).mark_bar().encode(
                x=alt.X('产品类别:N', sort='-y', title='产品类别'),
                y=alt.Y('毛利率百分比:Q', title='毛利率(%)'),
                color=alt.Color('产品类别:N', legend=None),
                tooltip=['产品类别', alt.Tooltip('毛利率百分比:Q', format='.2f')]
            ).properties(
                title='各产品类别毛利率对比',
                height=350
            )
            st.altair_chart(product_profitability_chart, use_container_width=True)
    
    with dimension_analysis_tabs[3]:
        st.subheader("销售渠道分析")
        channel_col1, channel_col2 = st.columns(2)
        
        with channel_col1:
            # 渠道销售分布
            channel_distribution_chart = create_comparison_barchart(
                filtered_sales_data, '渠道', primary_analysis_metric, 
                f'不同销售渠道{primary_analysis_metric}分布'
            )
            st.altair_chart(channel_distribution_chart, use_container_width=True)
        
        with channel_col2:
            # 渠道多维度关联分析
            st.subheader("渠道-客户群体关联分析")
            
            # 创建渠道与客户群体的交叉分析
            channel_customer_analysis = filtered_sales_data.groupby(['渠道', '性别群体', '年龄群体']).agg({
                '销售金额': 'sum',
                '客户数量': 'sum'
            }).reset_index()
            
            # 使用Plotly创建并行类别图展示复杂关系
            parallel_categories_figure = px.parallel_categories(
                channel_customer_analysis,
                dimensions=['渠道', '性别群体', '年龄群体'],
                color='销售金额',
                color_continuous_scale='Blues',
                title="销售渠道与客户群体的关联分析"
            )
            st.plotly_chart(parallel_categories_figure, use_container_width=True)
    
    # -----------------------------
    # 星期销售模式分析模块
    # -----------------------------
    st.header("星期销售模式分析")
    
    # 定义星期的正确顺序
    chinese_weekday_order = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
    
    # 按星期聚合销售数据
    weekday_sales_pattern = filtered_sales_data.groupby('星期')['销售金额'].sum().reindex(chinese_weekday_order).reset_index()
    
    # 创建星期销售模式图表
    weekday_sales_chart = alt.Chart(weekday_sales_pattern).mark_bar().encode(
        x=alt.X('星期:N', sort=chinese_weekday_order, title='星期'),
        y=alt.Y('销售金额:Q', title='销售金额'),
        color=alt.Color('星期:N', legend=None),
        tooltip=['星期', alt.Tooltip('销售金额:Q', format=',.2f')]
    ).properties(
        title='各星期销售金额分布模式',
        height=350
    )
    
    st.altair_chart(weekday_sales_chart, use_container_width=True)
    
    # 星期模式洞察
    peak_weekday = weekday_sales_pattern.loc[weekday_sales_pattern['销售金额'].idxmax(), '星期']
    lowest_weekday = weekday_sales_pattern.loc[weekday_sales_pattern['销售金额'].idxmin(), '星期']
    
    st.info(f"""
    **星期销售模式洞察**:
    - 销售高峰通常出现在 **{peak_weekday}**
    - 销售低谷通常出现在 **{lowest_weekday}**
    - 周末（星期六、星期日）与工作日的销售模式存在明显差异
    """)
    
    # -----------------------------
    # 数据表格和导出功能
    # -----------------------------
    st.header("详细数据查询")
    
    with st.expander("查看筛选后的详细数据"):
        # 显示筛选后的数据表格
        st.dataframe(
            filtered_sales_data.sort_values(['订单日期', '门店所在城市']),
            use_container_width=True
        )
        
        # 数据导出功能
        export_csv_data = filtered_sales_data.to_csv(index=False).encode('utf-8')
        current_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        st.download_button(
            label="导出筛选数据为CSV文件",
            data=export_csv_data,
            file_name=f"uniqlo_sales_analysis_{current_timestamp}.csv",
            mime="text/csv",
            help="下载当前筛选条件下的详细销售数据"
        )
    
    # -----------------------------
    # 数据质量报告模块
    # -----------------------------
    st.header("数据质量评估")
    
    with st.expander("数据质量详细报告"):
        # 生成数据质量指标
        quality_report = generate_data_quality_report(sales_data)
        
        # 显示数据质量指标
        quality_col1, quality_col2, quality_col3, quality_col4 = st.columns(4)
        
        with quality_col1:
            st.metric("数据总记录数", f"{quality_report['总记录数']:,}")
        
        with quality_col2:
            st.metric("缺失值数量", quality_report['缺失值数量'])
        
        with quality_col3:
            st.metric("重复记录数", quality_report['重复记录数'])
        
        with quality_col4:
            st.metric("覆盖城市数量", quality_report['覆盖城市数量'])
        
        # 数据质量说明
        st.write("**数据质量评估说明**:")
        st.write(f"""
        - 数据时间范围: {quality_report['数据时间范围']}
        - 数据完整性: 缺失值比例 {(quality_report['缺失值数量']/quality_report['总记录数'])*100:.2f}%
        - 数据唯一性: 重复记录比例 {(quality_report['重复记录数']/quality_report['总记录数'])*100:.2f}%
        - 业务覆盖度: {quality_report['产品类别数量']}个产品类别
        """)
    
    # -----------------------------
    # 业务洞察和建议模块
    # -----------------------------
    st.header("业务洞察与策略建议")
    
    with st.expander("查看详细分析洞察"):
        # 自动生成基于数据的业务洞察
        top_performing_city = filtered_sales_data.groupby('门店所在城市')['销售金额'].sum().idxmax()
        top_selling_category = filtered_sales_data.groupby('产品类别')['销售金额'].sum().idxmax()
        best_performing_channel = filtered_sales_data.groupby('渠道')['销售金额'].sum().idxmax()
        most_profitable_category = filtered_sales_data.groupby('产品类别')['利润'].sum().idxmax()
        
        # 计算关键比率
        overall_margin = (filtered_sales_data['利润'].sum() / filtered_sales_data['销售金额'].sum()) * 100
        online_offline_ratio = filtered_sales_data[filtered_sales_data['渠道'] == '线上']['销售金额'].sum() / \
                             filtered_sales_data[filtered_sales_data['渠道'] == '线下']['销售金额'].sum()
        
        st.success(f"""
        **核心业务洞察**:
        
        **市场表现分析**:
        - 销售表现最佳城市: **{top_performing_city}**
        - 最畅销产品类别: **{top_selling_category}**
        - 盈利能力最强品类: **{most_profitable_category}**
        - 最有效销售渠道: **{best_performing_channel}**
        
        **财务健康度**:
        - 整体毛利率: **{overall_margin:.2f}%**
        - 线上/线下销售比率: **{online_offline_ratio:.2f}**
        - 分析数据量: **{len(filtered_sales_data):,}** 条交易记录
        
        **策略建议**:
        - 在 **{top_performing_city}** 的成功运营经验值得在其他城市推广
        - 重点投资 **{top_selling_category}** 和 **{most_profitable_category}** 的产品线
        - 优化 **{best_performing_channel}** 渠道的客户体验和营销投入
        - 根据各城市毛利率差异调整区域定价和促销策略
        """)
    
    # -----------------------------
    # 页脚和信息说明
    # -----------------------------
    st.markdown("---")
    footer_col1, footer_col2 = st.columns([3, 1])
    
    with footer_col1:
        st.caption(f"数据来源: Uniqlo销售数据集 | 分析生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        st.caption("技术支持: Streamlit数据分析框架 | 武汉理工大学 & EFREI Paris 合作项目")
    
    with footer_col2:
        st.caption("v1.0 | 销售分析仪表板")

# -----------------------------
# 应用启动入口
# -----------------------------
if __name__ == "__main__":
    # 设置环境变量（如果需要）
    # os.environ['EXAMPLE_ENV_VAR'] = 'value'
    
    # 启动Streamlit应用
    main()