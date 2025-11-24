import pandas as pd
import numpy as np

# 读取数据
df = pd.read_csv('Uniqlo sales data.csv', encoding='utf-8')

# 初步检查数据
print("数据形状:", df.shape)
print("\n前5行数据:")
print(df.head())
print("\n数据基本信息:")
print(df.info())
print("\n缺失值统计:")
print(df.isnull().sum())

# 检查并处理缺失值
print("缺失值情况:")
missing_data = df.isnull().sum()
print(missing_data[missing_data > 0])

# 如果有缺失值，根据情况处理
# 对于数值列，可以用均值/中位数填充
# 对于分类列，可以用众数或'Unknown'填充
numeric_columns = ['客户数量', '销售金额', '订单数量', '购买的产品数量', '成本', '单价', '利润']
categorical_columns = ['门店所在城市', '渠道', '性别群体', '年龄群体', '产品类别', '星期']

# 填充数值列的缺失值（如果有）
for col in numeric_columns:
    if col in df.columns and df[col].isnull().sum() > 0:
        df[col].fillna(df[col].median(), inplace=True)

# 填充分类列的缺失值（如果有）
for col in categorical_columns:
    if col in df.columns and df[col].isnull().sum() > 0:
        df[col].fillna('Unknown', inplace=True)

# 转换日期列
df['订单日期'] = pd.to_datetime(df['订单日期'], format='%Y年%m月%d日')

# 确保数值列的数据类型正确
for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# 检查转换后的数据类型
print("\n转换后的数据类型:")
print(df.dtypes)

# 检查销售金额、成本、利润等关键指标的合理性
print("销售金额统计:")
print(df['销售金额'].describe())

print("\n利润统计:")
print(df['利润'].describe())

# 识别可能的异常值（如负利润但需要结合业务理解）
negative_profit = df[df['利润'] < 0]
print(f"\n负利润记录数量: {len(negative_profit)}")

# 检查年龄群体的唯一值，确保一致性
print("\n年龄群体唯一值:")
print(df['年龄群体'].unique())

# 标准化年龄群体格式（如果需要）
age_mapping = {
    '<20': '20岁以下',
    '>=60': '60岁及以上'
    # 可以根据需要添加更多映射
}

df['年龄群体'] = df['年龄群体'].replace(age_mapping)

# 检查产品类别的一致性
print("\n产品类别唯一值:")
print(df['产品类别'].unique())

# 检查完全重复的行
duplicate_rows = df[df.duplicated()]
print(f"完全重复的行数: {len(duplicate_rows)}")

# 删除完全重复的行
df = df.drop_duplicates()

# 检查基于关键字段的重复（根据业务需求）
key_columns = ['商店ID', '订单日期', '性别群体', '年龄群体', '产品类别', '销售金额']
potential_duplicates = df[df.duplicated(subset=key_columns, keep=False)]
print(f"基于关键字段的潜在重复记录: {len(potential_duplicates)}")

# 验证数据逻辑一致性
def data_quality_check(dataframe):
    issues = []
    
    # 检查销售金额 = 单价 × 购买的产品数量
    amount_check = dataframe[abs(dataframe['销售金额'] - (dataframe['单价'] * dataframe['购买的产品数量'])) > 0.01]
    if len(amount_check) > 0:
        issues.append(f"销售金额与单价×数量不一致的记录: {len(amount_check)}")
    
    # 检查利润 = 销售金额 - 成本
    profit_check = dataframe[abs(dataframe['利润'] - (dataframe['销售金额'] - dataframe['成本'])) > 0.01]
    if len(profit_check) > 0:
        issues.append(f"利润计算不一致的记录: {len(profit_check)}")
    
    # 检查客户数量与订单数量的关系
    order_check = dataframe[dataframe['客户数量'] > dataframe['订单数量']]
    if len(order_check) > 0:
        issues.append(f"客户数量大于订单数量的记录: {len(order_check)}")
    
    return issues

quality_issues = data_quality_check(df)
print("数据质量问题:")
for issue in quality_issues:
    print(f"- {issue}")

# 保存清洗后的数据
df.to_csv('Uniqlo_sales_data_cleaned.csv', index=False, encoding='utf-8-sig')

# 生成数据清洗报告
def generate_cleaning_report(original_df, cleaned_df):
    report = {
        '原始数据行数': len(original_df),
        '清洗后数据行数': len(cleaned_df),
        '删除的重复行': len(original_df) - len(cleaned_df) + len(cleaned_df[cleaned_df.duplicated()]),
        '处理缺失值数量': original_df.isnull().sum().sum() - cleaned_df.isnull().sum().sum(),
        '数据列数': len(cleaned_df.columns)
    }
    return report

cleaning_report = generate_cleaning_report(pd.read_csv('Uniqlo sales data.csv', encoding='utf-8'), df)
print("\n数据清洗报告:")
for key, value in cleaning_report.items():
    print(f"{key}: {value}")

print(f"\n清洗后的数据已保存为: Uniqlo_sales_data_cleaned.csv")

