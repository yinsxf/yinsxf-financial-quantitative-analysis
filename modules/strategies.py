"""
量化交易策略模块
负责实现各种交易策略的回测
"""
import pandas as pd
import numpy as np


def double_ma_strategy(df, short_period=5, long_period=20):
    """
    双均线交叉策略
    
    参数:
        df: 股票数据DataFrame
        short_period: 短期均线周期
        long_period: 长期均线周期
    
    返回:
        DataFrame: 添加了策略信号和收益的数据
    """
    df = df.copy()
    
    # 计算均线（如果不存在）
    if f'ma{short_period}' not in df.columns:
        df[f'ma{short_period}'] = df['close'].rolling(window=short_period).mean()
    if f'ma{long_period}' not in df.columns:
        df[f'ma{long_period}'] = df['close'].rolling(window=long_period).mean()
    
    # 生成信号
    df['signal'] = 0
    df.loc[df[f'ma{short_period}'] > df[f'ma{long_period}'], 'signal'] = 1
    
    # 持仓状态（当天收盘后持仓，下一天开始生效）
    df['position'] = df['signal'].shift(1).fillna(0)
    
    # 策略收益
    df['strategy_return'] = df['position'] * df['return']
    
    # 累计收益
    df['cum_return'] = (1 + df['return']).cumprod()
    df['cum_strategy_return'] = (1 + df['strategy_return']).cumprod()
    
    return df


def rsi_strategy(df, rsi_period=14, oversold=30, overbought=70):
    """
    RSI超买超卖策略
    
    参数:
        df: 股票数据DataFrame
        rsi_period: RSI周期
        oversold: 超卖阈值
        overbought: 超买阈值
    
    返回:
        DataFrame: 添加了策略信号和收益的数据
    """
    df = df.copy()
    
    # 计算RSI（如果不存在）
    if 'rsi' not in df.columns:
        from modules.indicators import add_rsi
        df = add_rsi(df, rsi_period)
    
    # 生成信号：RSI < 超卖线买入，RSI > 超买线卖出
    df['signal'] = 0
    df.loc[df['rsi'] < oversold, 'signal'] = 1  # 超卖，买入
    df.loc[df['rsi'] > overbought, 'signal'] = -1  # 超买，卖出
    
    # 持仓状态
    df['position'] = df['signal'].shift(1).fillna(0)
    df.loc[df['position'] == -1, 'position'] = 0  # 卖出转为空仓
    
    # 策略收益
    df['strategy_return'] = df['position'] * df['return']
    
    # 累计收益
    df['cum_return'] = (1 + df['return']).cumprod()
    df['cum_strategy_return'] = (1 + df['strategy_return']).cumprod()
    
    return df


def bollinger_strategy(df, period=20, std_dev=2):
    """
    突破布林带策略
    
    参数:
        df: 股票数据DataFrame
        period: 布林带周期
        std_dev: 标准差倍数
    
    返回:
        DataFrame: 添加了策略信号和收益的数据
    """
    df = df.copy()
    
    # 计算布林带（如果不存在）
    if 'bb_upper' not in df.columns:
        from modules.indicators import add_bollinger_bands
        df = add_bollinger_bands(df, period, std_dev)
    
    # 生成信号：突破上轨卖出，突破下轨买入
    df['signal'] = 0
    df.loc[df['close'] < df['bb_lower'], 'signal'] = 1  # 突破下轨，买入
    df.loc[df['close'] > df['bb_upper'], 'signal'] = -1  # 突破上轨，卖出
    
    # 持仓状态
    df['position'] = df['signal'].shift(1).fillna(0)
    df.loc[df['position'] == -1, 'position'] = 0
    
    # 策略收益
    df['strategy_return'] = df['position'] * df['return']
    
    # 累计收益
    df['cum_return'] = (1 + df['return']).cumprod()
    df['cum_strategy_return'] = (1 + df['strategy_return']).cumprod()
    
    return df


def calculate_strategy_metrics(df):
    """
    计算策略评估指标
    
    参数:
        df: 包含策略收益的DataFrame
    
    返回:
        dict: 策略评估指标
    """
    metrics = {}
    
    # 检查是否有足够的数据
    if len(df) == 0 or 'cum_strategy_return' not in df.columns:
        return {
            'total_return': 0.0,
            'buy_hold_return': 0.0,
            'annual_return': 0.0,
            'sharpe_ratio': 0.0,
            'max_drawdown': 0.0,
            'win_rate': 0.0
        }
    
    # 总收益率
    total_return = (df['cum_strategy_return'].iloc[-1] - 1) * 100
    buy_hold_return = (df['cum_return'].iloc[-1] - 1) * 100
    
    metrics['total_return'] = float(total_return) if not np.isnan(total_return) else 0.0
    metrics['buy_hold_return'] = float(buy_hold_return) if not np.isnan(buy_hold_return) else 0.0
    
    # 年化收益率
    days = len(df)
    if days > 0:
        annual_return = ((1 + metrics['total_return']/100) ** (252/days) - 1) * 100
        metrics['annual_return'] = float(annual_return) if not np.isnan(annual_return) else 0.0
    else:
        metrics['annual_return'] = 0.0
    
    # 夏普比率
    strategy_mean = df['strategy_return'].mean()
    strategy_std = df['strategy_return'].std()
    
    if strategy_std > 0 and not np.isnan(strategy_std):
        sharpe = (strategy_mean / strategy_std) * np.sqrt(252)
        metrics['sharpe_ratio'] = float(sharpe) if not np.isnan(sharpe) else 0.0
    else:
        metrics['sharpe_ratio'] = 0.0
    
    # 最大回撤
    cummax = df['cum_strategy_return'].cummax()
    drawdown = (df['cum_strategy_return'] - cummax) / cummax
    max_dd = drawdown.min() * 100
    metrics['max_drawdown'] = float(max_dd) if not np.isnan(max_dd) else 0.0
    
    # 胜率
    win_trades = (df['strategy_return'] > 0).sum()
    total_trades = (df['strategy_return'] != 0).sum()
    
    if total_trades > 0:
        win_rate = (win_trades / total_trades * 100)
        metrics['win_rate'] = float(win_rate) if not np.isnan(win_rate) else 0.0
    else:
        metrics['win_rate'] = 0.0
    
    return metrics


def nine_yang_strategy(df, min_days=9, max_amplitude=0.08, max_body_ratio=0.7):
    """
    九阳神功策略（K线必杀技）
    
    核心逻辑：
    - 连续9根振幅较小、实体较小的阳线为主
    - 中间允许不超过3根小阴线或十字星
    - 识别庄家温和吸筹的形态
    
    参数：
        df: 股票数据DataFrame
        min_days: 最少连续天数（默认9）
        max_amplitude: 最大振幅阈值（默认8%，放宽条件）
        max_body_ratio: 最大实体比例（默认70%，放宽条件）
    
    返回：
        DataFrame: 添加了策略信号和收益的数据
    """
    df = df.copy()
    
    # 计算单日振幅和实体比例
    df['amplitude'] = (df['high'] - df['low']) / df['close'].shift(1)
    df['amplitude'] = df['amplitude'].fillna(0)
    
    df['body'] = abs(df['close'] - df['open'])
    df['body_ratio'] = df['body'] / (df['high'] - df['low'])
    df['body_ratio'] = df['body_ratio'].fillna(0).replace([np.inf, -np.inf], 0)
    
    # 判断是否为小K线（振幅和实体都较小）
    df['is_small_candle'] = (
        (df['amplitude'] <= max_amplitude) & 
        (df['body_ratio'] <= max_body_ratio)
    )
    
    # 标记阳线、阴线
    df['is_yang'] = df['close'] > df['open']
    df['is_yin'] = df['close'] < df['open']
    
    # 计算日涨跌幅
    df['daily_return'] = df['close'].pct_change()
    
    # 检测连续小阳线组合
    df['signal'] = 0
    df['position'] = 0
    
    for i in range(min_days, len(df)):
        window = df.iloc[i-min_days:i]
        
        # 检查这个窗口是否符合九阳神功
        small_count = window['is_small_candle'].sum()
        yang_count = window['is_yang'].sum()
        yin_count = window['is_yin'].sum()
        
        # 检查是否有大实体K线（涨跌幅>6%）
        has_big_candle = (abs(window['daily_return']) > 0.06).any()
        
        # 优化后的条件：
        # 1. 至少有7根小K线（允许2根稍大的K线）
        # 2. 阳线数量 >= 6 （占三分之二）
        # 3. 阴线数量 <= 3
        # 4. 没有大幅涨跌（>6%）的K线
        if (small_count >= min_days - 2 and 
            yang_count >= 6 and 
            yin_count <= 3 and
            not has_big_candle):
            # 第10天产生买入信号
            if i < len(df):
                df.loc[df.index[i], 'signal'] = 1
    
    # 持仓状态：买入后持有，直到达到止盈/止损条件
    in_position = False
    entry_idx = 0
    
    for i in range(len(df)):
        if df['signal'].iloc[i] == 1:
            in_position = True
            entry_idx = i
        
        if in_position:
            df.loc[df.index[i], 'position'] = 1
            
            # 止损：单日跌幅 > 5%
            if i > 0 and df['daily_return'].iloc[i] < -0.05:
                in_position = False
                df.loc[df.index[i], 'position'] = 0
            
            # 止盈：持有超过20天，或累计收益 > 15%
            if i - entry_idx >= 20:
                in_position = False
            elif i > entry_idx:
                entry_price = df['close'].iloc[entry_idx]
                current_price = df['close'].iloc[i]
                gain = (current_price - entry_price) / entry_price
                if gain >= 0.15:
                    in_position = False
    
    # 策略收益
    df['strategy_return'] = df['position'] * df['return']
    df['strategy_return'] = df['strategy_return'].fillna(0)
    
    # 累计收益
    df['cum_return'] = (1 + df['return'].fillna(0)).cumprod()
    df['cum_strategy_return'] = (1 + df['strategy_return']).cumprod()
    
    return df


def independent_sideways_strategy(df, min_period=20, max_period=60, 
                                  sideways_range=0.05, volume_threshold=1.5):
    """
    独立横盘策略（庄家控盘识别术）
    
    核心逻辑：
    - 个股在1-3个月内呈现连续小上下影线K线、小实体K线或十字线
    - 价格在某一水平直线±5%范围内摆动
    - 横盘末期放量突破时介入
    
    参数：
        df: 股票数据DataFrame
        min_period: 最少横盘天数（默认20）
        max_period: 最多横盘天数（默认60）
        sideways_range: 横盘区间范围（默认±5%）
        volume_threshold: 突破时成交量放大倍数（默认1.5倍）
    
    返回：
        DataFrame: 添加了策略信号和收益的数据
    """
    df = df.copy()
    
    # 计算成交量均线
    df['volume_ma20'] = df['volume'].rolling(window=20).mean()
    
    # 初始化信号
    df['signal'] = 0
    df['position'] = 0
    df['sideways_base'] = np.nan  # 横盘基准价
    df['sideways_upper'] = np.nan  # 横盘上轨
    df['sideways_lower'] = np.nan  # 横盘下轨
    
    # 滑动窗口检测横盘
    for i in range(min_period, len(df)):
        for period in range(min_period, min(max_period, i)):
            window = df.iloc[i-period:i]
            
            # 计算该区间的价格波动范围
            price_mean = window['close'].mean()
            price_std = window['close'].std()
            price_range = (window['close'].max() - window['close'].min()) / price_mean
            
            # 判断是否为横盘：价格波动在±sideways_range范围内
            if price_range <= sideways_range * 2:
                # 找到横盘区间，记录基准价
                df.loc[df.index[i], 'sideways_base'] = price_mean
                df.loc[df.index[i], 'sideways_upper'] = price_mean * (1 + sideways_range)
                df.loc[df.index[i], 'sideways_lower'] = price_mean * (1 - sideways_range)
                
                # 检查是否放量突破上轨
                current_close = df['close'].iloc[i]
                current_volume = df['volume'].iloc[i]
                avg_volume = window['volume'].mean()
                
                if (current_close > price_mean * (1 + sideways_range) and
                    current_volume > avg_volume * volume_threshold):
                    # 放量向上突破，产生买入信号
                    df.loc[df.index[i], 'signal'] = 1
                    break
    
    # 持仓管理：买入后持有，直到跌破横盘区间下轨止损
    in_position = False
    entry_lower = 0
    
    for i in range(len(df)):
        if df['signal'].iloc[i] == 1:
            in_position = True
            entry_lower = df['sideways_lower'].iloc[i]
        
        if in_position:
            df.loc[df.index[i], 'position'] = 1
            
            # 止损条件：跌破横盘区间下轨
            if df['close'].iloc[i] < entry_lower:
                in_position = False
                df.loc[df.index[i], 'position'] = 0
            
            # 止盈条件：涨幅达到横盘区间高度的2-3倏，或放量滞涨
            if i > 0:
                entry_price = df['close'].iloc[i-1]
                current_price = df['close'].iloc[i]
                gain = (current_price - entry_price) / entry_price
                
                # 目标位：横盘高度的2.5倍
                target = sideways_range * 2 * 2.5
                if gain >= target:
                    in_position = False
                    df.loc[df.index[i], 'position'] = 0
    
    # 策略收益
    df['strategy_return'] = df['position'] * df['return']
    df['strategy_return'] = df['strategy_return'].fillna(0)
    
    # 累计收益
    df['cum_return'] = (1 + df['return'].fillna(0)).cumprod()
    df['cum_strategy_return'] = (1 + df['strategy_return']).cumprod()
    
    return df
