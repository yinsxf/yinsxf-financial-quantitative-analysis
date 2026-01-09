"""
可视化模块
负责生成K线图、收盘价走势图、成交量柱状图等
"""
import os
import matplotlib.pyplot as plt
import mplfinance as mpf
import matplotlib
import matplotlib.font_manager as fm
matplotlib.use('Agg')

# 检测并设置可用的中文字体
def get_chinese_font():
    """获取系统中可用的中文字体"""
    font_list = ['SimHei', 'Microsoft YaHei', 'STHeiti', 'STSong', 'SimSun', 'KaiTi']
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    
    for font in font_list:
        if font in available_fonts:
            return font
    return 'DejaVu Sans'  # 备用字体

chinese_font = get_chinese_font()

# 设置全局字体配置
plt.rcParams['font.sans-serif'] = [chinese_font]
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 13
plt.rcParams['axes.titlesize'] = 18
plt.rcParams['axes.labelsize'] = 15
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12
plt.rcParams['legend.fontsize'] = 13


def plot_kline(df, stock_code, save_path='static/images/kline.png'):
    """
    绘制K线图
    
    参数:
        df: 清洗后的股票数据DataFrame
        stock_code: 股票代码
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    # 准备数据：mplfinance需要特定的列名格式
    data = df.copy()
    data = data[['open', 'high', 'low', 'close', 'volume']].rename(
        columns={
            'open': 'Open',
            'high': 'High',
            'low': 'Low',
            'close': 'Close',
            'volume': 'Volume'
        }
    )
    
    # 添加均线数据（如果存在）
    mav = None
    if 'ma5' in df.columns and 'ma20' in df.columns:
        mav = (5, 20)
    
    # 自定义样式，确保中文显示
    mc = mpf.make_marketcolors(
        up='red', down='green',
        edge='inherit',
        wick='inherit',
        volume='inherit'
    )
    
    s = mpf.make_mpf_style(
        marketcolors=mc,
        gridstyle='-.',
        y_on_right=False,
        rc={
            'font.sans-serif': [chinese_font],
            'axes.unicode_minus': False,
            'font.size': 13,
            'axes.labelsize': 15,
            'xtick.labelsize': 12,
            'ytick.labelsize': 12,
        }
    )
    
    # 绘制K线图
    fig, axes = mpf.plot(
        data,
        type='candle',
        mav=mav,
        volume=True,
        title=f'{stock_code} K线图',
        ylabel='价格（元）',
        ylabel_lower='成交量（手）',
        style=s,
        figsize=(15, 8),
        returnfig=True,
        datetime_format='%Y-%m',
        xrotation=15
    )
    
    # 设置标题和坐标轴
    axes[0].set_title(f'{stock_code} K线图', fontsize=20, fontweight='bold', pad=15)
    axes[0].set_ylabel('价格（元）', fontsize=16, fontweight='bold')
    
    # 添加图例说明
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    
    legend_elements = [
        Patch(facecolor='red', edgecolor='black', label='阳线（涨）'),
        Patch(facecolor='green', edgecolor='black', label='阴线（跌）')
    ]
    
    # 如果有均线，添加均线图例
    if mav:
        legend_elements.extend([
            Line2D([0], [0], color='blue', linewidth=2, label='MA5（5日均线）'),
            Line2D([0], [0], color='red', linewidth=2, label='MA20（20日均线）')
        ])
    
    axes[0].legend(handles=legend_elements, loc='upper left', fontsize=13, 
                   framealpha=0.95, edgecolor='gray', fancybox=True)
    
    # 设置成交量子图的y轴标签
    axes[2].set_ylabel('成交量（手）', fontsize=16, fontweight='bold')
    axes[2].set_xlabel('日期', fontsize=16, fontweight='bold')
    
    # 保存图片
    fig.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    print(f"K线图已保存至: {save_path}")
    return save_path


def plot_close_price(df, stock_code, save_path='static/images/close_price.png'):
    """
    绘制收盘价走势图
    
    参数:
        df: 清洗后的股票数据DataFrame
        stock_code: 股票代码
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    fig, ax = plt.subplots(figsize=(15, 8), dpi=100)
    
    # 绘制收盘价
    ax.plot(df.index, df['close'], label='收盘价', linewidth=2.5, color='#2E86AB')
    
    # 绘制均线（如果存在）
    if 'ma5' in df.columns:
        ax.plot(df.index, df['ma5'], label='MA5（5日均线）', linewidth=2, color='#F24236', alpha=0.8)
    if 'ma10' in df.columns:
        ax.plot(df.index, df['ma10'], label='MA10（10日均线）', linewidth=2, color='#F6AE2D', alpha=0.8)
    if 'ma20' in df.columns:
        ax.plot(df.index, df['ma20'], label='MA20（20日均线）', linewidth=2, color='#55A630', alpha=0.8)
    
    ax.set_title(f'{stock_code} 收盘价走势图', fontsize=20, fontweight='bold', pad=20)
    ax.set_xlabel('日期', fontsize=16)
    ax.set_ylabel('价格（元）', fontsize=16)
    ax.legend(loc='best', fontsize=14, framealpha=0.95, edgecolor='gray')
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
    
    # 旋转x轴标签
    plt.xticks(rotation=45, ha='right')
    
    plt.tight_layout(pad=2)
    plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    print(f"收盘价走势图已保存至: {save_path}")
    return save_path


def plot_volume(df, stock_code, save_path='static/images/volume.png'):
    """
    绘制成交量柱状图
    
    参数:
        df: 清洗后的股票数据DataFrame
        stock_code: 股票代码
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    fig, ax = plt.subplots(figsize=(15, 8), dpi=100)
    
    # 根据涨跌设置颜色
    colors = ['#EF4444' if df.loc[date, 'close'] >= df.loc[date, 'open'] 
              else '#10B981' for date in df.index]
    
    # 绘制成交量柱状图
    ax.bar(df.index, df['volume'], color=colors, alpha=0.7, width=0.8, label='成交量')
    
    # 绘制成交量均线（如果存在）
    if 'volume_ma5' in df.columns:
        ax.plot(df.index, df['volume_ma5'], label='MA5（5日均量）', 
                linewidth=2.5, color='#FFA500', alpha=0.9)
    
    ax.set_title(f'{stock_code} 成交量柱状图', fontsize=20, fontweight='bold', pad=20)
    ax.set_xlabel('日期', fontsize=16)
    ax.set_ylabel('成交量（手）', fontsize=16)
    
    # 添加完整的图例说明
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    
    legend_elements = [
        Patch(facecolor='#EF4444', alpha=0.7, label='上涨日成交量'),
        Patch(facecolor='#10B981', alpha=0.7, label='下跌日成交量')
    ]
    
    # 如果有均线，添加均线图例
    if 'volume_ma5' in df.columns:
        legend_elements.append(
            Line2D([0], [0], color='#FFA500', linewidth=2.5, label='MA5（5日均量）')
        )
    
    ax.legend(handles=legend_elements, loc='upper left', fontsize=14, 
              framealpha=0.95, edgecolor='gray', fancybox=True)
    
    ax.grid(True, alpha=0.3, axis='y', linestyle='--', linewidth=0.8)
    
    # 旋转x轴标签
    plt.xticks(rotation=45, ha='right')
    
    plt.tight_layout(pad=2)
    plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    print(f"成交量柱状图已保存至: {save_path}")
    return save_path


def plot_strategy_returns(df, stock_code, save_path='static/images/strategy_returns.png'):
    """
    绘制策略收益曲线对比图
    
    参数:
        df: 包含策略信号和收益的DataFrame
        stock_code: 股票代码
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    fig, ax = plt.subplots(figsize=(15, 8), dpi=100)
    
    # 计算累计收益率
    if 'strategy_return' in df.columns:
        df['cum_strategy_return'] = (1 + df['strategy_return']).cumprod() - 1
        df['cum_buy_hold_return'] = (1 + df['return']).cumprod() - 1
        
        # 绘制策略收益曲线
        ax.plot(df.index, df['cum_strategy_return'] * 100, 
                label='策略收益', linewidth=2.5, color='#EF4444')
        
        # 绘制买入持有收益曲线
        ax.plot(df.index, df['cum_buy_hold_return'] * 100, 
                label='买入持有收益', linewidth=2.5, color='#3B82F6', alpha=0.7)
        
        # 添加0基准线
        ax.axhline(y=0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
        
        ax.set_title(f'{stock_code} 策略收益对比', fontsize=20, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=16)
        ax.set_ylabel('累计收益率（%）', fontsize=16)
        ax.legend(loc='best', fontsize=14, framealpha=0.95, edgecolor='gray')
        ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
        
        # 旋转x轴标签
        plt.xticks(rotation=45, ha='right')
        
        plt.tight_layout(pad=2)
        plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        
        print(f"策略收益对比图已保存至: {save_path}")
        return save_path
    else:
        print("数据中没有策略收益信息")
        return None


def plot_strategy_signals(df, stock_code, save_path='static/images/strategy_signals.png'):
    """
    绘制带信号标注的K线图
    
    参数:
        df: 包含策略信号的DataFrame
        stock_code: 股票代码
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10), dpi=100, 
                                    gridspec_kw={'height_ratios': [3, 1]})
    
    # 上图：价格 + 信号
    ax1.plot(df.index, df['close'], label='收盘价', linewidth=2, color='#2E86AB')
    
    # 绘制均线（如果有）
    if 'ma5' in df.columns:
        ax1.plot(df.index, df['ma5'], label='MA5', linewidth=1.5, 
                color='#F24236', alpha=0.6, linestyle='--')
    if 'ma20' in df.columns:
        ax1.plot(df.index, df['ma20'], label='MA20', linewidth=1.5, 
                color='#55A630', alpha=0.6, linestyle='--')
    
    # 标注买入信号
    if 'signal' in df.columns:
        buy_signals = df[df['signal'] == 1]
        sell_signals = df[df['signal'] == -1]
        
        if not buy_signals.empty:
            ax1.scatter(buy_signals.index, buy_signals['close'], 
                       marker='^', color='red', s=120, label='买入信号', 
                       zorder=5, edgecolors='black', linewidths=1.5)
        
        if not sell_signals.empty:
            ax1.scatter(sell_signals.index, sell_signals['close'], 
                       marker='v', color='green', s=120, label='卖出信号', 
                       zorder=5, edgecolors='black', linewidths=1.5)
    
    ax1.set_title(f'{stock_code} 策略信号标注', fontsize=20, fontweight='bold', pad=20)
    ax1.set_ylabel('价格（元）', fontsize=16)
    ax1.legend(loc='best', fontsize=12, framealpha=0.95, edgecolor='gray')
    ax1.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
    
    # 下图：持仓状态
    if 'position' in df.columns:
        colors = ['red' if pos > 0 else 'green' if pos < 0 else 'gray' 
                 for pos in df['position']]
        ax2.bar(df.index, df['position'], color=colors, alpha=0.6, width=0.8)
        ax2.set_ylabel('持仓状态', fontsize=14)
        ax2.set_xlabel('日期', fontsize=16)
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=1)
        ax2.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
    
    # 旋转x轴标签
    plt.xticks(rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    print(f"策略信号标注图已保存至: {save_path}")
    return save_path


def plot_drawdown(df, stock_code, save_path='static/images/drawdown.png'):
    """
    绘制回撤曲线图
    
    参数:
        df: 包含策略收益的DataFrame
        stock_code: 股票代码
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    fig, ax = plt.subplots(figsize=(15, 6), dpi=100)
    
    if 'strategy_return' in df.columns:
        # 计算累计收益
        cum_returns = (1 + df['strategy_return']).cumprod()
        
        # 计算回撤
        running_max = cum_returns.cummax()
        drawdown = (cum_returns - running_max) / running_max * 100
        
        # 绘制回撤曲线
        ax.fill_between(df.index, drawdown, 0, color='#EF4444', alpha=0.3)
        ax.plot(df.index, drawdown, linewidth=2, color='#DC2626', label='策略回撤')
        
        # 添加0基准线
        ax.axhline(y=0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
        
        # 标注最大回撤点
        max_dd_idx = drawdown.idxmin()
        max_dd_value = drawdown.min()
        ax.scatter([max_dd_idx], [max_dd_value], color='red', s=150, 
                  zorder=5, edgecolors='black', linewidths=2)
        ax.annotate(f'最大回撤: {max_dd_value:.2f}%', 
                   xy=(max_dd_idx, max_dd_value),
                   xytext=(10, 20), textcoords='offset points',
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7),
                   arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0', color='black'),
                   fontsize=13, fontweight='bold')
        
        ax.set_title(f'{stock_code} 策略回撤分析', fontsize=20, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=16)
        ax.set_ylabel('回撤率（%）', fontsize=16)
        ax.legend(loc='best', fontsize=14, framealpha=0.95, edgecolor='gray')
        ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
        
        # 旋转x轴标签
        plt.xticks(rotation=45, ha='right')
        
        plt.tight_layout(pad=2)
        plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        
        print(f"回撤曲线图已保存至: {save_path}")
        return save_path
    else:
        print("数据中没有策略收益信息")
        return None


def plot_correlation_heatmap(stocks_dict, save_path='static/images/correlation_heatmap.png'):
    """
    绘制股票相关性热力图
    
    参数:
        stocks_dict: 股票数据字典 {stock_code: DataFrame}
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    import pandas as pd
    import seaborn as sns
    
    # 构建收益率矩阵
    returns_df = pd.DataFrame()
    for stock_code, df in stocks_dict.items():
        returns_df[stock_code] = df['return']
    
    # 计算相关性矩阵
    corr_matrix = returns_df.corr()
    
    fig, ax = plt.subplots(figsize=(10, 8), dpi=100)
    
    # 绘制热力图
    sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='RdYlGn', 
                center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8},
                ax=ax, vmin=-1, vmax=1)
    
    ax.set_title('股票收益率相关性热力图', fontsize=18, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    print(f"相关性热力图已保存至: {save_path}")
    return save_path


def plot_scatter(df1, df2, stock1, stock2, save_path='static/images/correlation_scatter.png'):
    """
    绘制两只股票的收益率散点图
    
    参数:
        df1: 股票A的DataFrame
        df2: 股票B的DataFrame
        stock1: 股票A代码
        stock2: 股票B代码
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    import numpy as np
    from scipy import stats
    
    fig, ax = plt.subplots(figsize=(10, 8), dpi=100)
    
    # 绘制散点图
    ax.scatter(df1['return'] * 100, df2['return'] * 100, 
              alpha=0.6, s=50, color='#3B82F6', edgecolors='black', linewidths=0.5)
    
    # 添加回归线
    slope, intercept, r_value, p_value, std_err = stats.linregress(
        df1['return'], df2['return']
    )
    line_x = np.array([df1['return'].min(), df1['return'].max()])
    line_y = slope * line_x + intercept
    ax.plot(line_x * 100, line_y * 100, 'r-', linewidth=2, 
           label=f'回归线 (R²={r_value**2:.3f})')
    
    # 添加参考线
    ax.axhline(y=0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    ax.axvline(x=0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    
    ax.set_title(f'{stock1} vs {stock2} 收益率散点图', 
                fontsize=18, fontweight='bold', pad=20)
    ax.set_xlabel(f'{stock1} 收益率 (%)', fontsize=14)
    ax.set_ylabel(f'{stock2} 收益率 (%)', fontsize=14)
    ax.legend(loc='best', fontsize=12)
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    print(f"散点图已保存至: {save_path}")
    return save_path


def plot_market_sentiment(sentiment_data, save_path='static/images/market_sentiment.png'):
    """
    绘制市场情绪指标图
    
    参数:
        sentiment_data: 情绪数据列表 [{'up': int, 'down': int, 'date': datetime}]
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10), dpi=100,
                                    gridspec_kw={'height_ratios': [2, 1]})
    
    dates = [item['date'] for item in sentiment_data]
    ups = [item['up'] for item in sentiment_data]
    downs = [item['down'] for item in sentiment_data]
    
    # 上图：涨跌家数堆叠图
    ax1.bar(dates, ups, label='上涨家数', color='#EF4444', alpha=0.8)
    ax1.bar(dates, downs, bottom=ups, label='下跌家数', color='#10B981', alpha=0.8)
    
    ax1.set_title('市场涨跌家数分布', fontsize=18, fontweight='bold', pad=20)
    ax1.set_ylabel('股票数量', fontsize=14)
    ax1.legend(loc='best', fontsize=12)
    ax1.grid(True, alpha=0.3, axis='y', linestyle='--', linewidth=0.8)
    
    # 下图：情绪指数（上涨家数比例）
    sentiment_index = [u / (u + d) * 100 if (u + d) > 0 else 50 
                      for u, d in zip(ups, downs)]
    
    ax2.plot(dates, sentiment_index, linewidth=2.5, color='#3B82F6', marker='o', markersize=5)
    ax2.fill_between(dates, sentiment_index, 50, 
                     where=[si > 50 for si in sentiment_index],
                     color='red', alpha=0.2, label='偏乐观区域')
    ax2.fill_between(dates, sentiment_index, 50,
                     where=[si < 50 for si in sentiment_index],
                     color='green', alpha=0.2, label='偏悲观区域')
    
    ax2.axhline(y=50, color='gray', linestyle='--', linewidth=1.5, label='中性线')
    ax2.axhline(y=70, color='red', linestyle=':', linewidth=1, alpha=0.5)
    ax2.axhline(y=30, color='green', linestyle=':', linewidth=1, alpha=0.5)
    
    ax2.set_title('市场情绪指数', fontsize=16, fontweight='bold', pad=15)
    ax2.set_xlabel('日期', fontsize=14)
    ax2.set_ylabel('上涨家数比例 (%)', fontsize=14)
    ax2.set_ylim(0, 100)
    ax2.legend(loc='best', fontsize=11)
    ax2.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
    
    # 旋转x轴标签
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    print(f"市场情绪指标图已保存至: {save_path}")
    return save_path


def plot_fundamental_analysis(df, stock_code, save_path='static/images/fundamental.png'):
    """
    绘制基本面分析图
    
    参数:
        df: 股票数据DataFrame
        stock_code: 股票代码
        save_path: 保存路径
    
    返回:
        str: 保存的文件路径
    """
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 10), dpi=100)
    
    # 1. 价格走势 + 均线
    ax1.plot(df.index, df['close'], label='收盘价', linewidth=2, color='#2E86AB')
    if 'ma20' in df.columns:
        ax1.plot(df.index, df['ma20'], label='MA20', linewidth=1.5, 
                color='#F24236', alpha=0.7, linestyle='--')
    if 'ma60' in df.columns:
        ax1.plot(df.index, df['ma60'], label='MA60', linewidth=1.5, 
                color='#55A630', alpha=0.7, linestyle='--')
    
    ax1.set_title('价格走势', fontsize=14, fontweight='bold')
    ax1.set_ylabel('价格 (元)', fontsize=12)
    ax1.legend(loc='best', fontsize=10)
    ax1.grid(True, alpha=0.3)
    
    # 2. 成交量
    colors = ['red' if df.loc[date, 'close'] >= df.loc[date, 'open'] 
             else 'green' for date in df.index]
    ax2.bar(df.index, df['volume'], color=colors, alpha=0.6, width=0.8)
    if 'volume_ma5' in df.columns:
        ax2.plot(df.index, df['volume_ma5'], label='MA5', 
                linewidth=2, color='orange', alpha=0.8)
    
    ax2.set_title('成交量', fontsize=14, fontweight='bold')
    ax2.set_ylabel('成交量 (手)', fontsize=12)
    ax2.legend(loc='best', fontsize=10)
    ax2.grid(True, alpha=0.3, axis='y')
    
    # 3. 涨跌分布
    returns = df['return'] * 100
    ax3.hist(returns, bins=50, color='#3B82F6', alpha=0.7, edgecolor='black')
    ax3.axvline(x=0, color='red', linestyle='--', linewidth=2, label='零轴')
    ax3.axvline(x=returns.mean(), color='green', linestyle='--', linewidth=2, 
               label=f'均值: {returns.mean():.2f}%')
    
    ax3.set_title('涨跌幅分布', fontsize=14, fontweight='bold')
    ax3.set_xlabel('涨跌幅 (%)', fontsize=12)
    ax3.set_ylabel('频数', fontsize=12)
    ax3.legend(loc='best', fontsize=10)
    ax3.grid(True, alpha=0.3, axis='y')
    
    # 4. 波动率走势
    rolling_vol = df['return'].rolling(window=20).std() * 100
    ax4.plot(df.index, rolling_vol, linewidth=2, color='#DC2626')
    ax4.fill_between(df.index, rolling_vol, alpha=0.3, color='#EF4444')
    ax4.axhline(y=rolling_vol.mean(), color='blue', linestyle='--', 
               linewidth=2, label=f'平均: {rolling_vol.mean():.2f}%')
    
    ax4.set_title('20日波动率', fontsize=14, fontweight='bold')
    ax4.set_ylabel('波动率 (%)', fontsize=12)
    ax4.set_xlabel('日期', fontsize=12)
    ax4.legend(loc='best', fontsize=10)
    ax4.grid(True, alpha=0.3)
    
    # 旋转x轴标签
    for ax in [ax1, ax2, ax4]:
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    fig.suptitle(f'{stock_code} 基本面分析', fontsize=18, fontweight='bold', y=0.995)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    print(f"基本面分析图已保存至: {save_path}")
    return save_path
