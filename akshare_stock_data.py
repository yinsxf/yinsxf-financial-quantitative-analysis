import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime

def get_single_stock_data(stock_code, start_date, end_date):
    """
    获取单只股票的历史数据
    
    参数:
        stock_code: 股票代码，例如 '000001' 或 '600000'
        start_date: 开始日期，格式 'YYYYMMDD'
        end_date: 结束日期，格式 'YYYYMMDD'
    
    返回:
        DataFrame: 股票历史数据
    """
    try:
        stock_data = ak.stock_zh_a_hist(
            symbol=stock_code,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="qfq"
        )
        return stock_data
    except Exception as e:
        print(f"获取股票 {stock_code} 数据失败: {e}")
        return None

def get_multiple_stocks_data(stock_codes, start_date, end_date):
    """
    获取多只股票的历史数据
    
    参数:
        stock_codes: 股票代码列表
        start_date: 开始日期，格式 'YYYYMMDD'
        end_date: 结束日期，格式 'YYYYMMDD'
    
    返回:
        dict: 字典，key为股票代码，value为对应的DataFrame
    """
    stocks_data = {}
    for code in stock_codes:
        data = get_single_stock_data(code, start_date, end_date)
        if data is not None:
            stocks_data[code] = data
    return stocks_data

def clean_stock_data(df, handle_missing='drop', fill_method='ffill'):
    """
    数据清洗函数
    
    参数:
        df: 原始股票数据DataFrame
        handle_missing: 缺失值处理方式，'drop'删除或'fill'填充
        fill_method: 填充方法，'ffill'前向填充，'bfill'后向填充，'mean'均值填充
    
    返回:
        DataFrame: 清洗后的数据
    """
    df_clean = df.copy()
    
    # 重命名列名为英文
    column_mapping = {
        '日期': 'date',
        '股票代码': 'code',
        '开盘': 'open',
        '收盘': 'close',
        '最高': 'high',
        '最低': 'low',
        '成交量': 'volume',
        '成交额': 'amount',
        '振幅': 'amplitude',
        '涨跌幅': 'change_pct',
        '涨跌额': 'change',
        '换手率': 'turnover'
    }
    df_clean = df_clean.rename(columns=column_mapping)
    
    # 转换日期格式并设为索引
    df_clean['date'] = pd.to_datetime(df_clean['date'])
    df_clean.set_index('date', inplace=True)
    
    # 检查缺失值
    print(f"\n缺失值统计:")
    print(df_clean.isnull().sum())
    
    # 处理缺失值
    if handle_missing == 'drop':
        df_clean = df_clean.dropna()
        print(f"\n删除缺失值后数据行数: {len(df_clean)}")
    elif handle_missing == 'fill':
        if fill_method == 'ffill':
            df_clean = df_clean.fillna(method='ffill')
        elif fill_method == 'bfill':
            df_clean = df_clean.fillna(method='bfill')
        elif fill_method == 'mean':
            numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
            df_clean[numeric_cols] = df_clean[numeric_cols].fillna(df_clean[numeric_cols].mean())
        print(f"\n使用{fill_method}方法填充缺失值")
    
    # 删除重复行
    before_drop = len(df_clean)
    df_clean = df_clean.drop_duplicates()
    after_drop = len(df_clean)
    if before_drop != after_drop:
        print(f"删除了 {before_drop - after_drop} 行重复数据")
    
    # 添加收益率列
    df_clean['return'] = df_clean['close'].pct_change()
    
    # 添加对数收益率
    df_clean['log_return'] = np.log(df_clean['close'] / df_clean['close'].shift(1))
    
    # 添加涨跌标记 (1表示上涨，0表示下跌)
    df_clean['direction'] = (df_clean['close'] > df_clean['open']).astype(int)
    
    # 添加价格区间
    df_clean['price_range'] = df_clean['high'] - df_clean['low']
    
    # 添加平均价格
    df_clean['avg_price'] = (df_clean['high'] + df_clean['low'] + df_clean['close']) / 3
    
    # 添加波动率 (5日)
    df_clean['volatility_5'] = df_clean['return'].rolling(window=5).std()
    
    # 添加移动平均线
    df_clean['ma5'] = df_clean['close'].rolling(window=5).mean()
    df_clean['ma10'] = df_clean['close'].rolling(window=10).mean()
    df_clean['ma20'] = df_clean['close'].rolling(window=20).mean()
    
    # 添加成交量移动平均
    df_clean['volume_ma5'] = df_clean['volume'].rolling(window=5).mean()
    
    # 数据类型转换
    numeric_columns = ['open', 'close', 'high', 'low', 'volume', 'amount', 
                       'return', 'log_return', 'price_range', 'avg_price', 
                       'volatility_5', 'ma5', 'ma10', 'ma20', 'volume_ma5']
    for col in numeric_columns:
        if col in df_clean.columns:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
    
    # 排序（按日期升序）
    df_clean = df_clean.sort_index()
    
    return df_clean

def clean_multiple_stocks_data(stocks_dict, handle_missing='drop', fill_method='ffill'):
    """
    清洗多只股票数据
    
    参数:
        stocks_dict: 股票数据字典
        handle_missing: 缺失值处理方式
        fill_method: 填充方法
    
    返回:
        dict: 清洗后的股票数据字典
    """
    cleaned_stocks = {}
    for code, data in stocks_dict.items():
        print(f"\n{'='*50}")
        print(f"清洗股票 {code} 的数据")
        print(f"{'='*50}")
        cleaned_data = clean_stock_data(data, handle_missing, fill_method)
        cleaned_stocks[code] = cleaned_data
    return cleaned_stocks

def save_to_excel(data_dict, filename="stock_data_cleaned.xlsx"):
    """
    将清洗后的股票数据保存到Excel文件
    
    参数:
        data_dict: 股票数据字典
        filename: 保存的文件名
    """
    with pd.ExcelWriter(filename) as writer:
        for stock_code, data in data_dict.items():
            data.to_excel(writer, sheet_name=stock_code)
    print(f"\n清洗后的数据已保存到 {filename}")

def analyze_cleaned_data(df):
    """
    分析清洗后的数据
    
    参数:
        df: 清洗后的DataFrame
    """
    print(f"\n{'='*50}")
    print("数据分析")
    print(f"{'='*50}")
    
    print(f"\n数据基本信息:")
    print(f"时间范围: {df.index.min()} 至 {df.index.max()}")
    print(f"数据行数: {len(df)}")
    print(f"列数: {len(df.columns)}")
    
    print(f"\n基础字段统计:")
    print(f"最高价: {df['high'].max():.2f}")
    print(f"最低价: {df['low'].min():.2f}")
    print(f"平均开盘价: {df['open'].mean():.2f}")
    print(f"平均收盘价: {df['close'].mean():.2f}")
    print(f"总成交量: {df['volume'].sum():,.0f}")
    
    print(f"\n收益率统计:")
    print(f"平均日收益率: {df['return'].mean()*100:.2f}%")
    print(f"收益率标准差: {df['return'].std()*100:.2f}%")
    print(f"最大单日收益率: {df['return'].max()*100:.2f}%")
    print(f"最小单日收益率: {df['return'].min()*100:.2f}%")
    print(f"正收益天数: {(df['return'] > 0).sum()}")
    print(f"负收益天数: {(df['return'] < 0).sum()}")
    
    print(f"\n涨跌统计:")
    print(f"上涨天数: {(df['direction'] == 1).sum()}")
    print(f"下跌天数: {(df['direction'] == 0).sum()}")
    
    print(f"\n数据描述统计:")
    print(df[['open', 'close', 'high', 'low', 'volume', 'return']].describe())

def main():
    print("=" * 50)
    print("1. 数据获取")
    print("=" * 50)
    
    stock_codes = ["000001", "600000", "000002"]
    start_date = "20240101"
    end_date = "20241231"
    
    print(f"获取股票数据: {stock_codes}")
    print(f"时间范围: {start_date} 至 {end_date}")
    
    stocks_data = get_multiple_stocks_data(stock_codes, start_date, end_date)
    
    for code, data in stocks_data.items():
        print(f"\n股票 {code}: 原始数据行数 {len(data)}")
        print(f"原始数据列名: {data.columns.tolist()}")
    
    print("\n" + "=" * 50)
    print("2. 数据清洗")
    print("=" * 50)
    
    cleaned_stocks = clean_multiple_stocks_data(stocks_data, handle_missing='drop', fill_method='ffill')
    
    print("\n" + "=" * 50)
    print("3. 数据分析")
    print("=" * 50)
    
    for code, data in cleaned_stocks.items():
        print(f"\n{'='*50}")
        print(f"股票 {code} 分析")
        print(f"{'='*50}")
        analyze_cleaned_data(data)
    
    print("\n" + "=" * 50)
    print("4. 保存数据")
    print("=" * 50)
    
    save_to_excel(cleaned_stocks, "清洗后的股票数据.xlsx")
    
    print("\n" + "=" * 50)
    print("清洗后的数据示例 (前5行)")
    print("=" * 50)
    for code, data in cleaned_stocks.items():
        print(f"\n股票 {code}:")
        print(data.head())

if __name__ == "__main__":
    main()
