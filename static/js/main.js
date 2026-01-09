// 全局变量存储已加载的股票列表
let loadedStocks = [];

// Tab 切换功能
function openTab(tabName) {
    // 隐藏所有tab内容
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(tab => tab.classList.remove('active'));
    
    // 移除所有tab按钮的active类
    const tabButtons = document.querySelectorAll('.tab-button');
    tabButtons.forEach(btn => btn.classList.remove('active'));
    
    // 显示选中的tab
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
}

// 数据获取与清洗
async function fetchData() {
    const codes = document.getElementById('stock-codes').value;
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    
    const resultBox = document.getElementById('data-result');
    resultBox.textContent = '正在获取数据...';
    resultBox.className = 'result-box show';
    
    try {
        const response = await fetch('/api/fetch_data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                codes: codes,
                start_date: startDate,
                end_date: endDate
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            resultBox.innerHTML = `
                <strong>✓ ${data.message}</strong><br>
                已加载股票：${data.stocks.join(', ')}
            `;
            
            // 更新全局股票列表
            loadedStocks = data.stocks;
            updateStockSelector();
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 更新股票选择器
function updateStockSelector() {
    const selector = document.getElementById('stock-selector');
    const indicatorSelector = document.getElementById('indicator-stock-selector');
    const strategySelector = document.getElementById('strategy-stock-selector');
    const extraSelector = document.getElementById('extra-stock-selector');
    
    // 清空旧选项
    if (selector) selector.innerHTML = '';
    if (indicatorSelector) indicatorSelector.innerHTML = '';
    if (strategySelector) strategySelector.innerHTML = '';
    if (extraSelector) extraSelector.innerHTML = '';
    
    if (loadedStocks.length === 0) {
        if (selector) selector.innerHTML = '<option value="">请先获取数据</option>';
        if (indicatorSelector) indicatorSelector.innerHTML = '<option value="">请先获取数据</option>';
        if (strategySelector) strategySelector.innerHTML = '<option value="">请先获取数据</option>';
        if (extraSelector) extraSelector.innerHTML = '<option value="">请先获取数据</option>';
        return;
    }
    
    // 添加股票选项
    loadedStocks.forEach(stock => {
        if (selector) {
            const option = document.createElement('option');
            option.value = stock;
            option.textContent = stock;
            selector.appendChild(option);
        }
        
        if (indicatorSelector) {
            const option = document.createElement('option');
            option.value = stock;
            option.textContent = stock;
            indicatorSelector.appendChild(option);
        }
        
        if (strategySelector) {
            const option = document.createElement('option');
            option.value = stock;
            option.textContent = stock;
            strategySelector.appendChild(option);
        }
        
        if (extraSelector) {
            const option = document.createElement('option');
            option.value = stock;
            option.textContent = stock;
            extraSelector.appendChild(option);
        }
    });
}

// 生成图表的通用函数
async function generateChart(chartType) {
    const selector = document.getElementById('stock-selector');
    const stockCode = selector.value;
    const resultBox = document.getElementById('visual-result');
    
    if (!stockCode) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = '<strong>✗ 错误：</strong>请先选择股票';
        return;
    }
    
    resultBox.textContent = '生成中...';
    resultBox.className = 'result-box show';
    
    const endpoints = {
        'kline': '/api/visual/kline',
        'close_price': '/api/visual/close_price',
        'volume': '/api/visual/volume'
    };
    
    try {
        const response = await fetch(endpoints[chartType], {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ stock_code: stockCode })
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            resultBox.innerHTML = `
                <strong>✓ ${data.message}</strong><br>
                <img src="${data.image_url}?t=${new Date().getTime()}" 
                     alt="图表" 
                     style="max-width: 100%; margin-top: 15px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            `;
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 计算指标的通用函数
async function calculateIndicator(indicatorType) {
    const selector = document.getElementById('indicator-stock-selector');
    const stockCode = selector.value;
    const resultBox = document.getElementById('indicator-result');
    
    if (!stockCode) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = '<strong>✗ 错误：</strong>请先选择股票';
        return;
    }
    
    resultBox.textContent = '计算中...';
    resultBox.className = 'result-box show';
    
    const endpoints = {
        'ma': '/api/indicator/ma',
        'macd': '/api/indicator/macd',
        'rsi': '/api/indicator/rsi',
        'volatility': '/api/indicator/volatility'
    };
    
    try {
        const response = await fetch(endpoints[indicatorType], {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ stock_code: stockCode })
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            resultBox.innerHTML = `<pre style="margin: 0; white-space: pre-wrap; font-size: 14px;">${data.message}</pre>`;
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 执行策略的通用函数
async function executeStrategy(strategyType) {
    const selector = document.getElementById('strategy-stock-selector');
    const stockCode = selector.value;
    const resultBox = document.getElementById('strategy-result');
    
    if (!stockCode) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = '<strong>✗ 错误：</strong>请先选择股票';
        return;
    }
    
    resultBox.textContent = '策略回测中...';
    resultBox.className = 'result-box show';
    
    const endpoints = {
        'double_ma': '/api/strategy/double_ma',
        'rsi': '/api/strategy/rsi',
        'bollinger': '/api/strategy/bollinger',
        'nine_yang': '/api/strategy/nine_yang',
        'sideways': '/api/strategy/sideways'
    };
    
    try {
        const response = await fetch(endpoints[strategyType], {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ stock_code: stockCode })
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            resultBox.innerHTML = `<pre style="margin: 0; white-space: pre-wrap; font-size: 14px;">${data.message}</pre>`;
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 生成策略可视化图表
async function visualizeStrategy() {
    const selector = document.getElementById('strategy-stock-selector');
    const stockCode = selector.value;
    const resultBox = document.getElementById('strategy-charts');
    
    if (!stockCode) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = '<strong>✗ 错误：</strong>请先选择股票';
        return;
    }
    
    resultBox.textContent = '生成图表中...';
    resultBox.className = 'result-box show';
    
    try {
        const response = await fetch('/api/strategy/visualize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ stock_code: stockCode })
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            
            // 显示3张图表
            const timestamp = new Date().getTime();
            resultBox.innerHTML = `
                <div style="margin-bottom: 20px;">
                    <h3 style="color: #2c3e50; margin-bottom: 10px;">📈 策略收益对比</h3>
                    <img src="/${data.images.returns}?t=${timestamp}" 
                         alt="收益曲线" 
                         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                </div>
                
                <div style="margin-bottom: 20px;">
                    <h3 style="color: #2c3e50; margin-bottom: 10px;">🎯 买卖信号标注</h3>
                    <img src="/${data.images.signals}?t=${timestamp}" 
                         alt="信号标注" 
                         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                </div>
                
                <div style="margin-bottom: 20px;">
                    <h3 style="color: #2c3e50; margin-bottom: 10px;">📉 策略回撤分析</h3>
                    <img src="/${data.images.drawdown}?t=${timestamp}" 
                         alt="回撤曲线" 
                         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                </div>
            `;
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 相关性分析
async function analyzeCorrelation() {
    const resultBox = document.getElementById('extra-result');
    
    resultBox.textContent = '分析中...';
    resultBox.className = 'result-box show';
    
    try {
        const response = await fetch('/api/extra/correlation', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'}
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            const timestamp = new Date().getTime();
            resultBox.innerHTML = `
                <pre style="margin: 0 0 20px 0; white-space: pre-wrap; font-size: 14px;">${data.message}</pre>
                
                <div style="margin-bottom: 20px;">
                    <h3 style="color: #2c3e50; margin-bottom: 10px;">🔥 相关性热力图</h3>
                    <img src="/${data.images.heatmap}?t=${timestamp}" 
                         alt="热力图" 
                         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                </div>
                
                <div style="margin-bottom: 20px;">
                    <h3 style="color: #2c3e50; margin-bottom: 10px;">📊 收益率散点图</h3>
                    <img src="/${data.images.scatter}?t=${timestamp}" 
                         alt="散点图" 
                         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                </div>
            `;
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 市场情绪分析
async function analyzeSentiment() {
    const resultBox = document.getElementById('extra-result');
    
    resultBox.textContent = '分析中...';
    resultBox.className = 'result-box show';
    
    try {
        const response = await fetch('/api/extra/sentiment', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'}
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            const timestamp = new Date().getTime();
            resultBox.innerHTML = `
                <pre style="margin: 0 0 20px 0; white-space: pre-wrap; font-size: 14px;">${data.message}</pre>
                
                <div style="margin-bottom: 20px;">
                    <h3 style="color: #2c3e50; margin-bottom: 10px;">📊 市场情绪指数</h3>
                    <img src="/${data.images.sentiment}?t=${timestamp}" 
                         alt="情绪指数" 
                         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                </div>
            `;
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 基本面指标分析
async function analyzeFundamental() {
    const selector = document.getElementById('extra-stock-selector');
    const stockCode = selector.value;
    const resultBox = document.getElementById('extra-result');
    
    if (!stockCode) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = '<strong>✗ 错误：</strong>请先选择股票';
        return;
    }
    
    resultBox.textContent = '分析中...';
    resultBox.className = 'result-box show';
    
    try {
        const response = await fetch('/api/extra/fundamental', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ stock_code: stockCode })
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            const timestamp = new Date().getTime();
            resultBox.innerHTML = `
                <pre style="margin: 0 0 20px 0; white-space: pre-wrap; font-size: 14px;">${data.message}</pre>
                
                <div style="margin-bottom: 20px;">
                    <h3 style="color: #2c3e50; margin-bottom: 10px;">📊 基本面分析图</h3>
                    <img src="/${data.images.fundamental}?t=${timestamp}" 
                         alt="基本面分析" 
                         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                </div>
            `;
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 通用API调用函数
async function apiCall(endpoint, resultBoxId) {
    const resultBox = document.getElementById(resultBoxId);
    resultBox.textContent = '处理中...';
    resultBox.className = 'result-box show';
    
    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({})
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultBox.className = 'result-box show success';
            // 如果返回了图片URL，显示图片
            if (data.image_url) {
                resultBox.innerHTML = `
                    <strong>✓ ${data.message}</strong><br>
                    <img src="${data.image_url}?t=${new Date().getTime()}" 
                         alt="图表" 
                         style="max-width: 100%; margin-top: 15px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                `;
            } else {
                resultBox.innerHTML = `<strong>✓ ${data.message}</strong>`;
            }
        } else {
            resultBox.className = 'result-box show error';
            resultBox.innerHTML = `<strong>✗ 错误：</strong>${data.message}`;
        }
    } catch (error) {
        resultBox.className = 'result-box show error';
        resultBox.innerHTML = `<strong>✗ 网络错误：</strong>${error.message}`;
    }
}

// 页面加载完成后的初始化
document.addEventListener('DOMContentLoaded', function() {
    console.log('金融量化分析系统已加载');
});
