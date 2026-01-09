from flask import Flask, render_template, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import akshare_stock_data as stock_module
from modules.visualization import plot_kline, plot_close_price, plot_volume, plot_strategy_returns, plot_strategy_signals, plot_drawdown
from modules.indicators import add_macd, add_rsi, add_bollinger_bands, add_kdj
from modules.strategies import double_ma_strategy, rsi_strategy, bollinger_strategy, calculate_strategy_metrics, nine_yang_strategy, independent_sideways_strategy

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # 用于session

# 配置数据库
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stock_data.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 定义用户表
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def __repr__(self):
        return f'<User {self.username}>'

# 定义股票数据记录表
class StockRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    stock_code = db.Column(db.String(10), nullable=False)
    strategy_name = db.Column(db.String(50), nullable=False)
    total_return = db.Column(db.Float)
    buy_hold_return = db.Column(db.Float)
    sharpe_ratio = db.Column(db.Float)
    max_drawdown = db.Column(db.Float)
    win_rate = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    user = db.relationship('User', backref='records')
    
    def __repr__(self):
        return f'<StockRecord {self.stock_code} - {self.strategy_name}>'

# 初始化数据库
with app.app_context():
    db.create_all()
    # 创建默认用户（如果不存在）
    if not User.query.filter_by(username='default').first():
        default_user = User(username='default')
        db.session.add(default_user)
        db.session.commit()

# 使用字典存储每个会话的数据
data_store = {}

@app.route('/')
def index():
    return render_template('index.html')

# ==================== 数据获取与清洗 ====================
@app.route('/api/fetch_data', methods=['POST'])
def fetch_data():
    try:
        data = request.json
        codes = data.get('codes', '').split(',')
        codes = [c.strip() for c in codes if c.strip()]
        start_date = data.get('start_date', '20240101')
        end_date = data.get('end_date', '20241231')
        
        # 生成会话标识
        if 'session_id' not in session:
            import uuid
            session['session_id'] = str(uuid.uuid4())
        
        session_id = session['session_id']
        
        # 获取原始数据
        stocks_data = stock_module.get_multiple_stocks_data(codes, start_date, end_date)
        
        # 清洗数据
        cleaned_stocks = stock_module.clean_multiple_stocks_data(
            stocks_data, 
            handle_missing='drop', 
            fill_method='ffill'
        )
        
        # 存储到对应的session
        data_store[session_id] = cleaned_stocks
        
        result = {
            'success': True,
            'message': f'成功获取并清洗 {len(cleaned_stocks)} 只股票数据',
            'stocks': list(cleaned_stocks.keys())
        }
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

def get_cleaned_stocks():
    """获取当前session的数据"""
    session_id = session.get('session_id')
    if not session_id or session_id not in data_store:
        return None
    return data_store[session_id]

# ==================== 可视化模块 ====================
@app.route('/api/visual/kline', methods=['POST'])
def visual_kline():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        # 检查是否有清洗后的数据
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        # 如果没有指定股票代码，使用第一只股票
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code]
        
        # 生成K线图
        save_path = f'static/images/kline_{stock_code}.png'
        plot_kline(df, stock_code, save_path)
        
        return jsonify({
            'success': True,
            'message': f'成功生成 {stock_code} K线图',
            'image_url': f'/static/images/kline_{stock_code}.png',
            'stock_code': stock_code
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/visual/close_price', methods=['POST'])
def visual_close_price():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code]
        
        # 生成收盘价走势图
        save_path = f'static/images/close_price_{stock_code}.png'
        plot_close_price(df, stock_code, save_path)
        
        return jsonify({
            'success': True,
            'message': f'成功生成 {stock_code} 收盘价走势图',
            'image_url': f'/static/images/close_price_{stock_code}.png',
            'stock_code': stock_code
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/visual/volume', methods=['POST'])
def visual_volume():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code]
        
        # 生成成交量柱状图
        save_path = f'static/images/volume_{stock_code}.png'
        plot_volume(df, stock_code, save_path)
        
        return jsonify({
            'success': True,
            'message': f'成功生成 {stock_code} 成交量柱状图',
            'image_url': f'/static/images/volume_{stock_code}.png',
            'stock_code': stock_code
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ==================== 指标计算模块 ====================
@app.route('/api/indicator/ma', methods=['POST'])
def indicator_ma():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code]
        
        # 检查是否已经有均线数据
        if 'ma5' in df.columns and 'ma20' in df.columns:
            summary = f"""
{stock_code} 均线指标计算完成：

5日均线(MA5):
- 最新值: {df['ma5'].iloc[-1]:.2f} 元
- 平均值: {df['ma5'].mean():.2f} 元
- 最大值: {df['ma5'].max():.2f} 元
- 最小值: {df['ma5'].min():.2f} 元

20日均线(MA20):
- 最新值: {df['ma20'].iloc[-1]:.2f} 元
- 平均值: {df['ma20'].mean():.2f} 元
- 最大值: {df['ma20'].max():.2f} 元
- 最小值: {df['ma20'].min():.2f} 元

当前趋势: {'MA5在MA20之上，看涨' if df['ma5'].iloc[-1] > df['ma20'].iloc[-1] else 'MA5在MA20之下，看跌'}
            """
            
            return jsonify({
                'success': True,
                'message': summary,
                'stock_code': stock_code
            })
        else:
            return jsonify({
                'success': False,
                'message': '数据中没有均线信息，请检查数据清洗步骤'
            })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/indicator/macd', methods=['POST'])
def indicator_macd():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code].copy()
        
        # 计算MACD指标
        df = add_macd(df)
        
        # 更新session中的数据
        session_id = session.get('session_id')
        if session_id:
            data_store[session_id][stock_code] = df
        
        summary = f"""
{stock_code} MACD指标计算完成：

MACD DIF(快线):
- 最新值: {df['macd_dif'].iloc[-1]:.4f}
- 平均值: {df['macd_dif'].mean():.4f}

MACD DEA(慢线):
- 最新值: {df['macd_dea'].iloc[-1]:.4f}
- 平均值: {df['macd_dea'].mean():.4f}

MACD柱(HIST):
- 最新值: {df['macd_hist'].iloc[-1]:.4f}
- 平均值: {df['macd_hist'].mean():.4f}

信号: {'MACD金叉，买入信号' if df['macd_hist'].iloc[-1] > 0 and df['macd_hist'].iloc[-2] <= 0 else 'MACD死叉，卖出信号' if df['macd_hist'].iloc[-1] < 0 and df['macd_hist'].iloc[-2] >= 0 else '无明显信号'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/indicator/rsi', methods=['POST'])
def indicator_rsi():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code].copy()
        
        # 计算RSI指标
        df = add_rsi(df)
        
        # 更新session中的数据
        session_id = session.get('session_id')
        if session_id:
            data_store[session_id][stock_code] = df
        
        rsi_current = df['rsi'].iloc[-1]
        
        # 判断超买超卖
        if rsi_current > 70:
            signal = '超买区域，考虑卖出'
        elif rsi_current < 30:
            signal = '超卖区域，考虑买入'
        else:
            signal = '正常区域，观望为主'
        
        summary = f"""
{stock_code} RSI指标计算完成：

RSI(14周期):
- 最新值: {rsi_current:.2f}
- 平均值: {df['rsi'].mean():.2f}
- 最大值: {df['rsi'].max():.2f}
- 最小值: {df['rsi'].min():.2f}

信号: {signal}

解读:
- RSI > 70: 超买，可能回落
- RSI < 30: 超卖，可能反弹
- 30 < RSI < 70: 正常范围
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/indicator/volatility', methods=['POST'])
def indicator_volatility():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code]
        
        # 检查是否已有波动率数据
        if 'volatility_5' in df.columns:
            vol_5 = df['volatility_5'].iloc[-1]
            vol_5_mean = df['volatility_5'].mean()
        else:
            vol_5 = None
            vol_5_mean = None
        
        # 计算20日波动率
        df_copy = df.copy()
        df_copy['volatility_20'] = df_copy['return'].rolling(window=20).std()
        vol_20 = df_copy['volatility_20'].iloc[-1]
        vol_20_mean = df_copy['volatility_20'].mean()
        
        # 年化波动率
        annual_vol = vol_20 * (252 ** 0.5) * 100 if vol_20 else 0
        
        summary = f"""
{stock_code} 波动率计算完成：
        """
        
        if vol_5 is not None:
            summary += f"""
5日波动率:
- 最新值: {vol_5*100:.2f}%
- 平均值: {vol_5_mean*100:.2f}%
            """
        
        summary += f"""
20日波动率:
- 最新值: {vol_20*100:.2f}%
- 平均值: {vol_20_mean*100:.2f}%

年化波动率: {annual_vol:.2f}%

解读:
- 波动率越大，风险越高
- 年化波动率 < 20%: 低波动
- 年化波动率 20%-40%: 中等波动
- 年化波动率 > 40%: 高波动
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ==================== 策略实现模块 ====================
@app.route('/api/strategy/double_ma', methods=['POST'])
def strategy_double_ma():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code].copy()
        
        # 执行双均线策略
        df = double_ma_strategy(df, short_period=5, long_period=20)
        
        # 计算策略评估指标
        metrics = calculate_strategy_metrics(df)
        
        # 保存到数据库
        try:
            default_user = User.query.filter_by(username='default').first()
            record = StockRecord(
                user_id=default_user.id,
                stock_code=stock_code,
                strategy_name='双均线交叉',
                total_return=metrics['total_return'],
                buy_hold_return=metrics['buy_hold_return'],
                sharpe_ratio=metrics['sharpe_ratio'],
                max_drawdown=metrics['max_drawdown'],
                win_rate=metrics['win_rate']
            )
            db.session.add(record)
            db.session.commit()
        except Exception as db_error:
            print(f'保存记录失败: {db_error}')
        
        # 更新session中的数据
        session_id = session.get('session_id')
        if session_id:
            data_store[session_id][stock_code] = df
        
        summary = f"""
{stock_code} 双均线交叉策略回测结果：

=== 策略参数 ===
短期均线: MA5 (5日)
长期均线: MA20 (20日)
信号逻辑: MA5 > MA20 做多，MA5 < MA20 做空

=== 策略表现 ===
策略总收益率: {metrics['total_return']:.2f}%
买入持有收益率: {metrics['buy_hold_return']:.2f}%
年化收益率: {metrics['annual_return']:.2f}%
夏普比率: {metrics['sharpe_ratio']:.2f}
最大回撤: {metrics['max_drawdown']:.2f}%
胜率: {metrics['win_rate']:.2f}%

=== 结果分析 ===
{'- 策略跑赢大盘 👍' if metrics['total_return'] > metrics['buy_hold_return'] else '- 策略跑输大盘 👎'}
{'- 夏普比率较高，风险调整后收益佳' if metrics['sharpe_ratio'] > 1 else '- 夏普比率较低，风险收益比不佳'}
{'- 回撤控制良好' if abs(metrics['max_drawdown']) < 20 else '- 回撤较大，风险高'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code,
            'metrics': metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/strategy/rsi', methods=['POST'])
def strategy_rsi():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code].copy()
        
        # 执行RSI策略
        df = rsi_strategy(df, rsi_period=14, oversold=30, overbought=70)
        
        # 计算策略评估指标
        metrics = calculate_strategy_metrics(df)
        
        # 保存到数据库
        try:
            default_user = User.query.filter_by(username='default').first()
            record = StockRecord(
                user_id=default_user.id,
                stock_code=stock_code,
                strategy_name='RSI超买超卖',
                total_return=metrics['total_return'],
                buy_hold_return=metrics['buy_hold_return'],
                sharpe_ratio=metrics['sharpe_ratio'],
                max_drawdown=metrics['max_drawdown'],
                win_rate=metrics['win_rate']
            )
            db.session.add(record)
            db.session.commit()
        except Exception as db_error:
            print(f'保存记录失败: {db_error}')
        
        # 更新session中的数据
        session_id = session.get('session_id')
        if session_id:
            data_store[session_id][stock_code] = df
        
        summary = f"""
{stock_code} RSI超买超卖策略回测结果：

=== 策略参数 ===
RSI周期: 14
超卖阈值: 30 (买入信号)
超买阈值: 70 (卖出信号)
信号逻辑: RSI < 30 做多，RSI > 70 做空

=== 策略表现 ===
策略总收益率: {metrics['total_return']:.2f}%
买入持有收益率: {metrics['buy_hold_return']:.2f}%
年化收益率: {metrics['annual_return']:.2f}%
夏普比率: {metrics['sharpe_ratio']:.2f}
最大回撤: {metrics['max_drawdown']:.2f}%
胜率: {metrics['win_rate']:.2f}%

=== 结果分析 ===
{'- 策略跑赢大盘 👍' if metrics['total_return'] > metrics['buy_hold_return'] else '- 策略跑输大盘 👎'}
{'- RSI策略适合震荡市，当前表现良好' if metrics['total_return'] > 0 else '- RSI策略在趋势市中表现不佳'}
{'- 胜率较高，策略可靠性好' if metrics['win_rate'] > 50 else '- 胜率较低，需谨慎使用'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code,
            'metrics': metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/strategy/bollinger', methods=['POST'])
def strategy_bollinger():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code].copy()
        
        # 执行布林带策略
        df = bollinger_strategy(df, period=20, std_dev=2)
        
        # 计算策略评估指标
        metrics = calculate_strategy_metrics(df)
        
        # 保存到数据库
        try:
            default_user = User.query.filter_by(username='default').first()
            record = StockRecord(
                user_id=default_user.id,
                stock_code=stock_code,
                strategy_name='突破布林带',
                total_return=metrics['total_return'],
                buy_hold_return=metrics['buy_hold_return'],
                sharpe_ratio=metrics['sharpe_ratio'],
                max_drawdown=metrics['max_drawdown'],
                win_rate=metrics['win_rate']
            )
            db.session.add(record)
            db.session.commit()
        except Exception as db_error:
            print(f'保存记录失败: {db_error}')
        
        # 更新session中的数据
        session_id = session.get('session_id')
        if session_id:
            data_store[session_id][stock_code] = df
        
        summary = f"""
{stock_code} 突破布林带策略回测结果：

=== 策略参数 ===
布林带周期: 20天
标准差倍数: 2倍
信号逻辑: 价格 < 下轨 做多，价格 > 上轨 做空

=== 策略表现 ===
策略总收益率: {metrics['total_return']:.2f}%
买入持有收益率: {metrics['buy_hold_return']:.2f}%
年化收益率: {metrics['annual_return']:.2f}%
夏普比率: {metrics['sharpe_ratio']:.2f}
最大回撤: {metrics['max_drawdown']:.2f}%
胜率: {metrics['win_rate']:.2f}%

=== 结果分析 ===
{'- 策略跑赢大盘 👍' if metrics['total_return'] > metrics['buy_hold_return'] else '- 策略跑输大盘 👎'}
{'- 布林带策略适合捕捉极端值反转' if abs(metrics['max_drawdown']) < 15 else '- 布林带突破信号较多，需过滤'}
{'- 整体表现稳健' if metrics['sharpe_ratio'] > 0.5 else '- 策略需要优化'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code,
            'metrics': metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/strategy/nine_yang', methods=['POST'])
def strategy_nine_yang():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code].copy()
        
        # 执行九阳神功策略（优化后的参数）
        df = nine_yang_strategy(df, min_days=9, max_amplitude=0.08, max_body_ratio=0.7)
        
        # 计算策略评估指标
        metrics = calculate_strategy_metrics(df)
        
        # 保存到数据库
        try:
            default_user = User.query.filter_by(username='default').first()
            record = StockRecord(
                user_id=default_user.id,
                stock_code=stock_code,
                strategy_name='九阳神功',
                total_return=metrics['total_return'],
                buy_hold_return=metrics['buy_hold_return'],
                sharpe_ratio=metrics['sharpe_ratio'],
                max_drawdown=metrics['max_drawdown'],
                win_rate=metrics['win_rate']
            )
            db.session.add(record)
            db.session.commit()
        except Exception as db_error:
            print(f'保存记录失败: {db_error}')
        
        # 更新session中的数据
        session_id = session.get('session_id')
        if session_id:
            data_store[session_id][stock_code] = df
        
        summary = f"""
{stock_code} 九阳神功策略回测结果：

=== 策略参数 ===
连续观察期：9天
小K线标准：振幅≤8%、实体比≤70%
阳线要求：至少6根（占三分之二）
阴线允许：最备3根
大K线排除：单日涨跌幅>6%
止损条件：单日跌幅>5%
止盈条件：持有20天或累计收益>15%

=== 策略原理 ===
小阳线密集排列显示庄家高度控盘，正在温和吸筹，
不希望价格大幅波动暴露意图。第10天后加仓买进，
后续即使短期调整也会有大行情。

=== 策略表现 ===
策略总收益率: {metrics['total_return']:.2f}%
买入持有收益率: {metrics['buy_hold_return']:.2f}%
年化收益率: {metrics['annual_return']:.2f}%
夏普比率: {metrics['sharpe_ratio']:.2f}
最大回撤: {metrics['max_drawdown']:.2f}%
胜率: {metrics['win_rate']:.2f}%

=== 结果分析 ===
{'✅ 策略跑赢大盘' if metrics['total_return'] > metrics['buy_hold_return'] else '❌ 策略跑输大盘'}
{'✅ 适合捕捉庄家吸筹阶段机会' if metrics['total_return'] > 0 else '⚠️ 需结合其他指标过滤'}
{'✅ 胜率较高，信号可靠' if metrics['win_rate'] > 50 else '⚠️ 信号较少，需耐心等待'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code,
            'metrics': metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/strategy/sideways', methods=['POST'])
def strategy_sideways():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code].copy()
        
        # 执行独立横盘策略
        df = independent_sideways_strategy(df, min_period=20, max_period=60, 
                                          sideways_range=0.05, volume_threshold=1.5)
        
        # 计算策略评估指标
        metrics = calculate_strategy_metrics(df)
        
        # 保存到数据库
        try:
            default_user = User.query.filter_by(username='default').first()
            record = StockRecord(
                user_id=default_user.id,
                stock_code=stock_code,
                strategy_name='独立横盘',
                total_return=metrics['total_return'],
                buy_hold_return=metrics['buy_hold_return'],
                sharpe_ratio=metrics['sharpe_ratio'],
                max_drawdown=metrics['max_drawdown'],
                win_rate=metrics['win_rate']
            )
            db.session.add(record)
            db.session.commit()
        except Exception as db_error:
            print(f'保存记录失败: {db_error}')
        
        # 更新session中的数据
        session_id = session.get('session_id')
        if session_id:
            data_store[session_id][stock_code] = df
        
        summary = f"""
{stock_code} 独立横盘策略回测结果：

=== 策略参数 ===
横盘周期：20-60天
横盘区间：±5%
放量阈值：1.5倍均量
止损位：横盘区间下轨
止盈位：横盘高度的2.5倍

=== 策略原理 ===
庄家不想让他人抄底，控制股价在自己成本区横盘吸筹。
横盘越久，筹码集中度越高，后期涨幅越大。
放量突破上轨时介入，此时庄家已吸筹完毕。

=== 策略表现 ===
策略总收益率: {metrics['total_return']:.2f}%
买入持有收益率: {metrics['buy_hold_return']:.2f}%
年化收益率: {metrics['annual_return']:.2f}%
夏普比率: {metrics['sharpe_ratio']:.2f}
最大回撤: {metrics['max_drawdown']:.2f}%
胜率: {metrics['win_rate']:.2f}%

=== 结果分析 ===
{'- 策略跑赢大盘 👍' if metrics['total_return'] > metrics['buy_hold_return'] else '- 策略跑输大盘 👎'}
{'- 适合识别庄家控盘股' if abs(metrics['max_drawdown']) < 15 else '- 需结合成交量分析'}
{'- 止损止盈明确，风险可控' if metrics['sharpe_ratio'] > 0.5 else '- 需优化参数'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code,
            'metrics': metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# 策略可视化接口
@app.route('/api/strategy/visualize', methods=['POST'])
def strategy_visualize():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code]
        
        # 检查是否包含策略数据
        if 'strategy_return' not in df.columns:
            return jsonify({
                'success': False,
                'message': '请先执行策略回测'
            })
        
        # 生成3张图
        returns_path = plot_strategy_returns(df, stock_code, 
                                             f'static/images/strategy_returns_{stock_code}.png')
        signals_path = plot_strategy_signals(df, stock_code, 
                                             f'static/images/strategy_signals_{stock_code}.png')
        drawdown_path = plot_drawdown(df, stock_code, 
                                      f'static/images/drawdown_{stock_code}.png')
        
        return jsonify({
            'success': True,
            'message': '策略可视化图表生成成功',
            'stock_code': stock_code,
            'images': {
                'returns': returns_path,
                'signals': signals_path,
                'drawdown': drawdown_path
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ==================== 拓展分析模块 ====================
@app.route('/api/extra/correlation', methods=['POST'])
def extra_correlation():
    try:
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if len(cleaned_stocks) < 2:
            return jsonify({
                'success': False,
                'message': '需要至少两只股票数据进行相关性分析'
            })
        
        # 获取前两只股票
        stock_codes = list(cleaned_stocks.keys())[:2]
        df1 = cleaned_stocks[stock_codes[0]]
        df2 = cleaned_stocks[stock_codes[1]]
        
        # 计算相关系数
        import numpy as np
        
        # 价格相关性
        price_corr = df1['close'].corr(df2['close'])
        
        # 收益率相关性
        return_corr = df1['return'].corr(df2['return'])
        
        # 成交量相关性
        volume_corr = df1['volume'].corr(df2['volume'])
        
        # 生成相关性热力图
        from modules.visualization import plot_correlation_heatmap
        heatmap_path = plot_correlation_heatmap(
            cleaned_stocks, 
            f'static/images/correlation_heatmap.png'
        )
        
        # 生成散点图
        from modules.visualization import plot_scatter
        scatter_path = plot_scatter(
            df1, df2, stock_codes[0], stock_codes[1],
            f'static/images/correlation_scatter.png'
        )
        
        summary = f"""
股票相关性分析结果：

=== 分析对象 ===
股票A: {stock_codes[0]}
股票B: {stock_codes[1]}
数据期间: {df1.index[0].strftime('%Y-%m-%d')} 至 {df1.index[-1].strftime('%Y-%m-%d')}

=== 相关性指标 ===
价格相关性: {price_corr:.4f}
收益率相关性: {return_corr:.4f}
成交量相关性: {volume_corr:.4f}

=== 解读 ===
{'- 价格高度正相关，走势一致' if price_corr > 0.7 else '- 价格中度相关' if price_corr > 0.3 else '- 价格相关性较弱'}
{'- 收益率高度正相关，同涨同跌' if return_corr > 0.7 else '- 收益率中度相关' if return_corr > 0.3 else '- 收益率相关性较弱'}
{'- 成交量同步性强' if volume_corr > 0.5 else '- 成交量同步性一般'}

建议:
{'两股可以作为组合投资，但注意分散风险' if return_corr > 0.7 else '两股相关性适中，适合组合配置' if return_corr > 0.3 else '两股相关性弱，组合可有效分散风险'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'images': {
                'heatmap': heatmap_path,
                'scatter': scatter_path
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/extra/sentiment', methods=['POST'])
def extra_sentiment():
    try:
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        # 计算市场情绪指标
        total_stocks = len(cleaned_stocks)
        
        # 最近一个交易日的涨跌情况
        up_count = 0
        down_count = 0
        flat_count = 0
        
        for stock_code, df in cleaned_stocks.items():
            if len(df) > 0:
                latest_return = df['return'].iloc[-1]
                if latest_return > 0:
                    up_count += 1
                elif latest_return < 0:
                    down_count += 1
                else:
                    flat_count += 1
        
        up_ratio = up_count / total_stocks * 100
        down_ratio = down_count / total_stocks * 100
        
        # 计算平均涨跌幅
        avg_returns = []
        for stock_code, df in cleaned_stocks.items():
            if len(df) > 0:
                avg_returns.append(df['return'].iloc[-1] * 100)
        
        import numpy as np
        avg_return = np.mean(avg_returns)
        
        # 计算近20日涨跌家数
        sentiment_data = []
        for i in range(min(20, len(list(cleaned_stocks.values())[0]))):
            day_up = 0
            day_down = 0
            for stock_code, df in cleaned_stocks.items():
                if len(df) > i:
                    if df['return'].iloc[-(i+1)] > 0:
                        day_up += 1
                    elif df['return'].iloc[-(i+1)] < 0:
                        day_down += 1
            sentiment_data.append({
                'up': day_up,
                'down': day_down,
                'date': list(cleaned_stocks.values())[0].index[-(i+1)]
            })
        
        sentiment_data.reverse()
        
        # 生成情绪指标图
        from modules.visualization import plot_market_sentiment
        sentiment_path = plot_market_sentiment(
            sentiment_data,
            f'static/images/market_sentiment.png'
        )
        
        # 判断市场情绪
        if up_ratio > 70:
            sentiment = '极度乐观 🚀'
        elif up_ratio > 55:
            sentiment = '偏乐观 😊'
        elif up_ratio > 45:
            sentiment = '中性 😐'
        elif up_ratio > 30:
            sentiment = '偏悲观 😟'
        else:
            sentiment = '极度悲观 😨'
        
        summary = f"""
市场情绪分析结果：

=== 样本信息 ===
分析股票数: {total_stocks}只
最近交易日: {list(cleaned_stocks.values())[0].index[-1].strftime('%Y-%m-%d')}

=== 涨跌家数 ===
上涨: {up_count}只 ({up_ratio:.1f}%)
下跌: {down_count}只 ({down_ratio:.1f}%)
平盘: {flat_count}只

=== 平均涨跌幅 ===
{avg_return:+.2f}%

=== 市场情绪 ===
{sentiment}

=== 解读 ===
{'- 市场超买，注意回调风险' if up_ratio > 70 else '- 市场活跃，多头氛围浓厚' if up_ratio > 55 else '- 市场震荡，方向不明' if up_ratio > 45 else '- 市场偏弱，空头氛围较重' if up_ratio > 30 else '- 市场恐慌，建议观望'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'images': {
                'sentiment': sentiment_path
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/extra/fundamental', methods=['POST'])
def extra_fundamental():
    try:
        data = request.json
        stock_code = data.get('stock_code', '')
        
        cleaned_stocks = get_cleaned_stocks()
        if not cleaned_stocks:
            return jsonify({
                'success': False,
                'message': '请先获取并清洗数据'
            })
        
        if not stock_code or stock_code not in cleaned_stocks:
            stock_code = list(cleaned_stocks.keys())[0]
        
        df = cleaned_stocks[stock_code]
        
        # 计算基本面指标
        import numpy as np
        
        # 价格指标
        current_price = df['close'].iloc[-1]
        avg_price_20 = df['close'].tail(20).mean()
        avg_price_60 = df['close'].tail(60).mean() if len(df) >= 60 else df['close'].mean()
        price_high = df['high'].max()
        price_low = df['low'].min()
        
        # 成交量指标
        avg_volume_20 = df['volume'].tail(20).mean()
        current_volume = df['volume'].iloc[-1]
        volume_ratio = current_volume / avg_volume_20 if avg_volume_20 > 0 else 0
        
        # 波动性指标
        volatility_20 = df['return'].tail(20).std() * 100
        
        # 趋势指标
        return_20d = (df['close'].iloc[-1] / df['close'].iloc[-20] - 1) * 100 if len(df) >= 20 else 0
        return_60d = (df['close'].iloc[-1] / df['close'].iloc[-60] - 1) * 100 if len(df) >= 60 else 0
        
        # 生成基本面分析图
        from modules.visualization import plot_fundamental_analysis
        fundamental_path = plot_fundamental_analysis(
            df, stock_code,
            f'static/images/fundamental_{stock_code}.png'
        )
        
        summary = f"""
{stock_code} 基本面指标分析：

=== 价格指标 ===
当前价格: {current_price:.2f} 元
20日均价: {avg_price_20:.2f} 元
60日均价: {avg_price_60:.2f} 元
历史最高: {price_high:.2f} 元
历史最低: {price_low:.2f} 元

=== 成交量指标 ===
当前成交量: {current_volume:.0f} 手
20日均量: {avg_volume_20:.0f} 手
量比: {volume_ratio:.2f}倍

=== 波动性指标 ===
20日波动率: {volatility_20:.2f}%

=== 趋势指标 ===
20日涨跌幅: {return_20d:+.2f}%
60日涨跌幅: {return_60d:+.2f}%

=== 综合评估 ===
{'- 价格处于高位，注意回调风险' if current_price > avg_price_60 * 1.1 else '- 价格相对均衡' if current_price > avg_price_60 * 0.9 else '- 价格处于低位，可关注'}
{'- 成交量放大，资金活跃' if volume_ratio > 1.5 else '- 成交量正常' if volume_ratio > 0.8 else '- 成交量萎缩，观望为主'}
{'- 波动率较高，风险较大' if volatility_20 > 3 else '- 波动率正常'}
        """
        
        return jsonify({
            'success': True,
            'message': summary,
            'stock_code': stock_code,
            'images': {
                'fundamental': fundamental_path
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ==================== 数据库查询接口 ====================
@app.route('/api/history/records', methods=['GET'])
def get_history_records():
    """获取历史回测记录"""
    try:
        # 获取查询参数
        limit = request.args.get('limit', 50, type=int)
        stock_code = request.args.get('stock_code', '')
        strategy_name = request.args.get('strategy', '')
        
        # 构建查询
        query = StockRecord.query
        
        if stock_code:
            query = query.filter_by(stock_code=stock_code)
        if strategy_name:
            query = query.filter_by(strategy_name=strategy_name)
        
        # 按时间降序排序并限制数量
        records = query.order_by(StockRecord.created_at.desc()).limit(limit).all()
        
        # 转换为字典列表
        result = [{
            'id': r.id,
            'stock_code': r.stock_code,
            'strategy': r.strategy_name,
            'total_return': round(r.total_return, 2) if r.total_return else 0,
            'buy_hold_return': round(r.buy_hold_return, 2) if r.buy_hold_return else 0,
            'sharpe_ratio': round(r.sharpe_ratio, 2) if r.sharpe_ratio else 0,
            'max_drawdown': round(r.max_drawdown, 2) if r.max_drawdown else 0,
            'win_rate': round(r.win_rate, 2) if r.win_rate else 0,
            'date': r.created_at.strftime('%Y-%m-%d %H:%M:%S')
        } for r in records]
        
        return jsonify({
            'success': True,
            'count': len(result),
            'records': result
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/history/stats', methods=['GET'])
def get_history_stats():
    """获取统计数据"""
    try:
        # 总记录数
        total_records = StockRecord.query.count()
        
        # 按策略统计
        strategies = db.session.query(
            StockRecord.strategy_name,
            db.func.count(StockRecord.id).label('count'),
            db.func.avg(StockRecord.total_return).label('avg_return')
        ).group_by(StockRecord.strategy_name).all()
        
        strategy_stats = [{
            'strategy': s.strategy_name,
            'count': s.count,
            'avg_return': round(s.avg_return, 2) if s.avg_return else 0
        } for s in strategies]
        
        # 最近的记录
        recent = StockRecord.query.order_by(StockRecord.created_at.desc()).limit(10).all()
        recent_records = [{
            'stock_code': r.stock_code,
            'strategy': r.strategy_name,
            'return': round(r.total_return, 2) if r.total_return else 0,
            'date': r.created_at.strftime('%Y-%m-%d %H:%M')
        } for r in recent]
        
        return jsonify({
            'success': True,
            'total_records': total_records,
            'strategies': strategy_stats,
            'recent': recent_records
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
