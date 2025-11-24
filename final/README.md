# Uniqlo销售数据分析仪表板

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)

基于Streamlit构建的交互式Uniqlo销售数据分析平台，提供多维度销售表现可视化、客户行为分析和业务洞察。

## 🌟 功能特点

### 核心分析功能
- **多维度数据分析**: 时间趋势、地理分布、客户群体、产品类别、销售渠道
- **交互式数据探索**: 动态筛选、实时计算、深度钻取
- **业务智能洞察**: 自动生成数据驱动的策略建议
- **数据质量监控**: 完整性、准确性、一致性评估

### 可视化能力
- **时间趋势分析**: 销售、利润、客户数量等指标的时间序列分析
- **地理分布分析**: 各城市销售表现和盈利能力对比
- **客户群体分析**: 性别、年龄群体的消费行为特征
- **产品表现分析**: 产品类别销售分布和利润率分析
- **渠道效率分析**: 线上线下渠道表现对比

## 📊 项目结构
uniqlo-sales-dashboard/
├── app.py # 主应用入口
├── requirements.txt # Python依赖包
├── README.md # 项目说明文档
├── sections/ # 功能模块
│ ├── init.py
│ ├── intro.py # 介绍页面
│ ├── overview.py # 概览分析
│ ├── deep_dives.py # 深度分析
│ └── conclusions.py # 结论洞察
├── utils/ # 工具函数
│ ├── init.py
│ ├── io.py # 数据加载
│ ├── prep.py # 数据预处理
│ ├── viz.py # 可视化函数
│ └── images.py # 图片处理
├── data/ # 数据文件目录
│ └── Uniqlo_sales_data_cleaned.csv
└── assets/ # 静态资源
├── WUT.png
└── efrei.png

text

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- 支持的操作系统：Windows, macOS, Linux

### 安装步骤

1. **克隆或下载项目**

bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
安装依赖包

bash
pip install -r requirements.txt
准备数据文件

将 Uniqlo_sales_data_cleaned.csv 文件放置在 data/ 目录下

数据文件应包含以下字段：

商店ID, 门店所在城市, 渠道, 性别群体, 年龄群体, 产品类别

客户数量, 销售金额, 订单数量, 购买的产品数量, 成本, 单价, 利润

订单日期, 星期

准备图片资源（可选）

将机构Logo图片 (WUT.png, efrei.png) 放置在 assets/ 目录下

如果图片不存在，系统会自动显示文本Logo

运行应用

bash
streamlit run app.py
访问应用

打开浏览器访问 http://localhost:8501

应用将自动加载并显示数据分析界面

📈 数据要求
数据格式
数据文件应为CSV格式，包含以下字段：

字段名	类型	说明
商店ID	数值	门店唯一标识
门店所在城市	文本	门店所在城市名称
渠道	分类	销售渠道（线上/线下）
性别群体	分类	客户性别分类
年龄群体	分类	客户年龄段分组
产品类别	分类	产品类别名称
客户数量	数值	交易客户数量
销售金额	数值	销售总金额
订单数量	数值	订单数量
购买的产品数量	数值	销售商品总数量
成本	数值	商品成本总额
单价	数值	商品单价
利润	数值	销售利润
订单日期	日期	订单发生日期（YYYY-MM-DD）
星期	分类	星期几
数据预处理
应用会自动进行以下数据预处理：

日期字段解析和格式化

数值字段类型转换

衍生指标计算（客单价、毛利率等）

数据质量检查

🎯 使用指南
导航结构
介绍页面

项目背景和技术架构

数据概览和质量报告

使用指南和字段说明

概览分析

核心KPI指标展示

时间趋势分析

快速业务洞察

深度分析

多维度对比分析

地理分布分析

客户群体分析

产品表现分析

渠道效率分析

结论洞察

业务洞察总结

策略建议

数据导出功能

数据质量报告

交互功能
数据筛选: 使用侧边栏控件筛选时间范围、城市、渠道等维度

指标选择: 选择主要分析指标进行多维度对比

图表交互: 悬停查看详细信息，点击图例筛选数据

数据导出: 下载筛选后的数据用于进一步分析

🔧 技术架构
前端技术
Streamlit: 快速构建数据应用的Python框架

Altair: 声明式统计可视化库

Plotly: 交互式图表库

数据处理
Pandas: 数据操作和分析

NumPy: 数值计算

PyArrow: 高效数据序列化

性能优化
数据缓存: 使用Streamlit缓存避免重复计算

懒加载: 按需加载模块和资源

数据聚合: 预聚合数据提升图表渲染性能

📋 开发指南
添加新的可视化图表
在 utils/viz.py 中添加新的图表函数

在相应的模块文件中调用新函数

更新导航和界面布局

扩展数据分析功能
在 utils/prep.py 中添加数据预处理逻辑

在 sections/ 下创建新的分析模块

在 app.py 中注册新的导航项

自定义样式
修改 utils/viz.py 中的图表主题函数来统一调整可视化样式：

python
def apply_chart_theme(chart):
    return chart.configure(
        background='white'
    ).configure_axis(
        gridColor='#e6e6e6'
    )
🐛 故障排除
常见问题
数据加载失败

检查数据文件路径和格式

验证CSV文件编码为UTF-8

确认数据文件包含必需的字段

图片加载失败

检查assets目录是否存在

验证图片文件格式和路径

系统会自动降级到文本Logo显示

依赖包安装失败

使用Python 3.8或更高版本

更新pip: pip install --upgrade pip

使用虚拟环境避免包冲突

应用启动失败

检查端口8501是否被占用

验证Streamlit安装: streamlit hello

查看控制台错误信息

日志和调试
启用详细日志输出：

bash
streamlit run app.py --logger.level=debug


Fork 本项目

创建功能分支: git checkout -b feature/新功能

提交更改: git commit -am '添加新功能'

推送分支: git push origin feature/新功能

提交Pull Request

代码规范
遵循PEP 8代码风格

添加适当的注释和文档

编写单元测试（如适用）

确保所有功能正常工作
