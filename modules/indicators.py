"""
技术指标计算模块
负责计算MACD、RSI、布林带等技术指标
"""
import pandas as pd
import numpy as np


def add_macd(df, short=12, long=26, signal=9):
    """
    计算MACD指标
    
    参数:
        df: 股票数据DataFrame
        short: 短期EMA周期
        long: 长期EMA周期
        signal: 信号线周期
    
    返回:
        DataFrame: 添加了MACD指标的数据
    """
    df = df.copy()
    df['ema_short'] = df['close'].ewm(span=short, adjust=False).mean()
    df['ema_long'] = df['close'].ewm(span=long, adjust=False).mean()
    df['macd_dif'] = df['ema_short'] - df['ema_long']
    df['macd_dea'] = df['macd_dif'].ewm(span=signal, adjust=False).mean()
    df['macd_hist'] = df['macd_dif'] - df['macd_dea']
    return df


def add_rsi(df, period=14):
    """
    计算RSI指标
    
    参数:
        df: 股票数据DataFrame
        period: RSI计算周期
    
    返回:
        DataFrame: 添加了RSI指标的数据
    """
    df = df.copy()
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))
    return df


def add_bollinger_bands(df, period=20, std_dev=2):
    """
    计算布林带指标
    
    参数:
        df: 股票数据DataFrame
        period: 移动平均周期
        std_dev: 标准差倍数
    
    返回:
        DataFrame: 添加了布林带指标的数据
    """
    df = df.copy()
    df['bb_middle'] = df['close'].rolling(window=period).mean()
    df['bb_std'] = df['close'].rolling(window=period).std()
    df['bb_upper'] = df['bb_middle'] + (df['bb_std'] * std_dev)
    df['bb_lower'] = df['bb_middle'] - (df['bb_std'] * std_dev)
    return df


def add_kdj(df, n=9, m1=3, m2=3):
    """
    计算KDJ指标
    
    参数:
        df: 股票数据DataFrame
        n: RSV计算周期
        m1: K值平滑参数
        m2: D值平滑参数
    
    返回:
        DataFrame: 添加了KDJ指标的数据
    """
    df = df.copy()
    low_list = df['low'].rolling(window=n).min()
    high_list = df['high'].rolling(window=n).max()
    rsv = (df['close'] - low_list) / (high_list - low_list) * 100
    
    df['kdj_k'] = rsv.ewm(com=m1-1).mean()
    df['kdj_d'] = df['kdj_k'].ewm(com=m2-1).mean()
    df['kdj_j'] = 3 * df['kdj_k'] - 2 * df['kdj_d']
    return df
