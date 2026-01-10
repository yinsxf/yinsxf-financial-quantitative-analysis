"""
金融量化分析系统 - Selenium自动化测试
开发者：徐振权（20232131071）
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service
import time
import os
import sys

class FinancialSystemTest:
    def __init__(self):
        """初始化测试环境"""
        self.url = "http://127.0.0.1:5000"
        options = webdriver.EdgeOptions()
        # options.add_argument('--headless')  # 取消注释可无界面运行
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        
        # 自动查找EdgeDriver
        try:
            # 尝试从系统PATH查找msedgedriver.exe
            edge_driver_path = None
            
            # 常见EdgeDriver位置
            possible_paths = [
                r"C:\Users\ASUS\Downloads\edgedriver_win64\msedgedriver.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedgedriver.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedgedriver.exe",
                os.path.join(os.getcwd(), "msedgedriver.exe"),
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    edge_driver_path = path
                    break
            
            if edge_driver_path:
                service = Service(executable_path=edge_driver_path)
                self.driver = webdriver.Edge(service=service, options=options)
            else:
                # 尝试使用默认方式（依赖selenium自动管理）
                self.driver = webdriver.Edge(options=options)
                
        except Exception as e:
            print(f"Edge启动失败: {e}")
            print("\n解决方案：")
            print("1. 下载EdgeDriver: https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/")
            print("2. 解压msedgedriver.exe到项目目录")
            print("3. 或添加到系统PATH环境变量")
            raise
        self.driver.maximize_window()
        self.test_results = []
        
    def log_result(self, test_name, status, message=""):
        """记录测试结果"""
        result = "✅ 通过" if status else "❌ 失败"
        self.test_results.append({
            'name': test_name,
            'status': status,
            'message': message
        })
        print(f"{result} - {test_name}: {message}")
    
    def test_page_load(self):
        """测试1: 页面加载"""
        try:
            self.driver.get(self.url)
            time.sleep(2)
            title = self.driver.title
            assert "金融" in title or "量化" in title
            self.log_result("页面加载", True, f"页面标题: {title}")
        except Exception as e:
            self.log_result("页面加载", False, str(e))
    
    def test_data_fetch(self):
        """测试2: 数据获取功能"""
        try:
            # 切换到数据获取Tab
            data_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), '数据获取')]")
            data_tab.click()
            time.sleep(2)
            
            print("检查Flask应用是否运行...")
            # 验证表单元素存在
            stock_input = self.driver.find_element(By.ID, "stock-codes")
            fetch_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '获取并清洗数据')]")
            
            # 检查默认值
            default_value = stock_input.get_attribute("value")
            print(f"股票代码默认值: {default_value}")
            
            # 确保按钮可点击
            if not fetch_btn.is_enabled():
                self.log_result("数据获取功能", False, "获取按钮不可点击")
                return
            
            # 点击获取按钮
            print("点击获取按钮...")
            fetch_btn.click()
            
            # 等待结果（增加等待时间60秒）
            print("等待数据获取...")
            wait = WebDriverWait(self.driver, 60)
            result = wait.until(EC.presence_of_element_located((By.ID, "data-result")))
            time.sleep(3)
            
            result_text = result.text
            print(f"返回结果: {result_text[:200]}")
            
            if "成功" in result_text or "数据已加载" in result_text or "000001" in result_text or "000002" in result_text:
                self.log_result("数据获取功能", True, "成功获取股票数据")
            else:
                self.log_result("数据获取功能", False, f"返回内容: {result_text[:100]}")
        except Exception as e:
            print(f"数据获取异常: {str(e)[:200]}")
            self.log_result("数据获取功能", False, f"Flask应用未启动或异常: {str(e)[:150]}")
    
    # ==================== 可视化模块测试 ====================
    
    def test_visualization_kline(self):
        """测试：K线图生成"""
        try:
            visual_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), '可视化')]")
            visual_tab.click()
            time.sleep(1)
            
            stock_select = self.driver.find_element(By.ID, "stock-selector")
            options = stock_select.find_elements(By.TAG_NAME, "option")
            if len(options) > 0:
                options[0].click()
            time.sleep(0.5)
            
            kline_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '生成K线图')]")
            kline_btn.click()
            
            print("等待K线图生成...")
            wait = WebDriverWait(self.driver, 20)
            result = wait.until(EC.presence_of_element_located((By.ID, "visual-result")))
            time.sleep(2)
            
            imgs = self.driver.find_elements(By.TAG_NAME, "img")
            if len(imgs) > 0 and imgs[0].get_attribute("src"):
                self.log_result("K线图生成", True, "成功")
            else:
                self.log_result("K线图生成", False, "未找到图片")
        except Exception as e:
            self.log_result("K线图生成", False, str(e)[:150])
    
    def test_visualization_close(self):
        """测试：收盘价走势图"""
        try:
            close_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '生成收盘价走势图')]")
            close_btn.click()
            
            wait = WebDriverWait(self.driver, 20)
            result = wait.until(EC.presence_of_element_located((By.ID, "visual-result")))
            time.sleep(2)
            
            result_text = result.text
            if "成功" in result_text or "收盘价" in result_text:
                self.log_result("收盘价走势图", True, "成功")
            else:
                self.log_result("收盘价走势图", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("收盘价走势图", False, str(e)[:150])
    
    def test_visualization_volume(self):
        """测试：成交量柱状图"""
        try:
            volume_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '生成成交量柱状图')]")
            volume_btn.click()
            
            wait = WebDriverWait(self.driver, 20)
            result = wait.until(EC.presence_of_element_located((By.ID, "visual-result")))
            time.sleep(2)
            
            result_text = result.text
            if "成功" in result_text or "成交量" in result_text:
                self.log_result("成交量柱状图", True, "成功")
            else:
                self.log_result("成交量柱状图", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("成交量柱状图", False, str(e)[:150])
    
    # ==================== 指标计算模块测试 ====================
    
    def test_indicator_ma(self):
        """测试：移动均线计算"""
        try:
            indicator_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), '指标计算')]")
            indicator_tab.click()
            time.sleep(1)
            
            stock_select = self.driver.find_element(By.ID, "indicator-stock-selector")
            options = stock_select.find_elements(By.TAG_NAME, "option")
            if len(options) > 0:
                options[0].click()
            time.sleep(0.5)
            
            ma_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '计算5日')]")
            ma_btn.click()
            
            print("等待均线计算...")
            wait = WebDriverWait(self.driver, 15)
            result = wait.until(EC.presence_of_element_located((By.ID, "indicator-result")))
            time.sleep(2)
            
            result_text = result.text
            if "成功" in result_text or "均线" in result_text or "MA" in result_text:
                self.log_result("移动均线计算", True, "成功")
            else:
                self.log_result("移动均线计算", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("移动均线计算", False, str(e)[:150])
    
    def test_indicator_macd(self):
        """测试：MACD计算"""
        try:
            macd_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '计算MACD指标')]")
            macd_btn.click()
            
            wait = WebDriverWait(self.driver, 15)
            result = wait.until(EC.presence_of_element_located((By.ID, "indicator-result")))
            time.sleep(2)
            
            result_text = result.text
            if "成功" in result_text or "MACD" in result_text:
                self.log_result("MACD计算", True, "成功")
            else:
                self.log_result("MACD计算", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("MACD计算", False, str(e)[:150])
    
    def test_indicator_rsi(self):
        """测试：RSI计算"""
        try:
            rsi_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '计算RSI指标')]")
            rsi_btn.click()
            
            wait = WebDriverWait(self.driver, 15)
            result = wait.until(EC.presence_of_element_located((By.ID, "indicator-result")))
            time.sleep(2)
            
            result_text = result.text
            if "成功" in result_text or "RSI" in result_text:
                self.log_result("RSI计算", True, "成功")
            else:
                self.log_result("RSI计算", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("RSI计算", False, str(e)[:150])
    
    def test_indicator_volatility(self):
        """测试：波动率计算"""
        try:
            vol_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '计算波动率')]")
            vol_btn.click()
            
            wait = WebDriverWait(self.driver, 15)
            result = wait.until(EC.presence_of_element_located((By.ID, "indicator-result")))
            time.sleep(2)
            
            result_text = result.text
            if "成功" in result_text or "波动率" in result_text:
                self.log_result("波动率计算", True, "成功")
            else:
                self.log_result("波动率计算", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("波动率计算", False, str(e)[:150])
    
    # ==================== 策略回测模块测试 ====================
        
    def test_strategy_double_ma(self):
        """测试：双均线策略"""
        try:
            strategy_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), '策略实现')]")
            strategy_tab.click()
            time.sleep(1)
                
            stock_select = self.driver.find_element(By.ID, "strategy-stock-selector")
            options = stock_select.find_elements(By.TAG_NAME, "option")
            if len(options) > 0:
                options[0].click()
            time.sleep(0.5)
                
            strategy_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '双均线交叉')]")
            strategy_btn.click()
                
            print("等待双均线策略回测...")
            wait = WebDriverWait(self.driver, 30)
            result = wait.until(EC.presence_of_element_located((By.ID, "strategy-result")))
            time.sleep(2)
                
            result_text = result.text
            if "收益率" in result_text or "夏普比率" in result_text or "回测" in result_text:
                self.log_result("双均线策略", True, "成功")
            else:
                self.log_result("双均线策略", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("双均线策略", False, str(e)[:150])
        
    def test_strategy_rsi(self):
        """测试：RSI策略"""
        try:
            rsi_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'RSI超买超卖')]")
            rsi_btn.click()
                
            wait = WebDriverWait(self.driver, 30)
            result = wait.until(EC.presence_of_element_located((By.ID, "strategy-result")))
            time.sleep(2)
                
            result_text = result.text
            if "收益率" in result_text or "回测" in result_text:
                self.log_result("RSI策略", True, "成功")
            else:
                self.log_result("RSI策略", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("RSI策略", False, str(e)[:150])
        
    def test_strategy_bollinger(self):
        """测试：布林带策略"""
        try:
            boll_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '突破布林带')]")
            boll_btn.click()
                
            wait = WebDriverWait(self.driver, 30)
            result = wait.until(EC.presence_of_element_located((By.ID, "strategy-result")))
            time.sleep(2)
                
            result_text = result.text
            if "收益率" in result_text or "回测" in result_text:
                self.log_result("布林带策略", True, "成功")
            else:
                self.log_result("布林带策略", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("布林带策略", False, str(e)[:150])
        
    def test_strategy_nine_yang(self):
        """测试：九阳神功策略"""
        try:
            nine_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '九阳神功')]")
            nine_btn.click()
                
            wait = WebDriverWait(self.driver, 30)
            result = wait.until(EC.presence_of_element_located((By.ID, "strategy-result")))
            time.sleep(2)
                
            result_text = result.text
            if "收益率" in result_text or "回测" in result_text:
                self.log_result("九阳神功策略", True, "成功")
            else:
                self.log_result("九阳神功策略", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("九阳神功策略", False, str(e)[:150])
        
    def test_strategy_sideways(self):
        """测试：独立横盘策略"""
        try:
            side_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '独立横盘')]")
            side_btn.click()
                
            wait = WebDriverWait(self.driver, 30)
            result = wait.until(EC.presence_of_element_located((By.ID, "strategy-result")))
            time.sleep(2)
                
            result_text = result.text
            if "收益率" in result_text or "回测" in result_text:
                self.log_result("独立横盘策略", True, "成功")
            else:
                self.log_result("独立横盘策略", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("独立横盘策略", False, str(e)[:150])
        
    def test_strategy_visualization(self):
        """测试：策略可视化"""
        try:
            visual_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '生成策略可视化图表')]")
            visual_btn.click()
                
            print("等待策略可视化生成...")
            wait = WebDriverWait(self.driver, 30)
            result = wait.until(EC.presence_of_element_located((By.ID, "strategy-charts")))
            time.sleep(3)
                
            imgs = result.find_elements(By.TAG_NAME, "img")
            if len(imgs) >= 3:
                self.log_result("策略可视化", True, f"成功生成{len(imgs)}张图表")
            else:
                self.log_result("策略可视化", False, f"仅生成{len(imgs)}张图表")
        except Exception as e:
            self.log_result("策略可视化", False, str(e)[:150])
    
    # ==================== 拓展分析模块测试 ====================
    
    def test_extra_correlation(self):
        """测试：相关性分析"""
        try:
            extra_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), '拓展分析')]")
            extra_tab.click()
            time.sleep(1)
            
            corr_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '相关性分析')]")
            corr_btn.click()
            
            print("等待相关性分析...")
            wait = WebDriverWait(self.driver, 60)  # 增加到60秒
            result = wait.until(EC.presence_of_element_located((By.ID, "extra-result")))
            time.sleep(5)  # 额外等待
            
            result_text = result.text
            imgs = result.find_elements(By.TAG_NAME, "img")
            if "成功" in result_text or len(imgs) >= 2:
                self.log_result("相关性分析", True, "成功")
            else:
                self.log_result("相关性分析", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("相关性分析", False, str(e)[:150])
    
    def test_extra_sentiment(self):
        """测试：市场情绪分析"""
        try:
            sent_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '市场情绪分析')]")
            sent_btn.click()
            
            wait = WebDriverWait(self.driver, 30)
            result = wait.until(EC.presence_of_element_located((By.ID, "extra-result")))
            time.sleep(3)
            
            result_text = result.text
            if "成功" in result_text or "情绪" in result_text:
                self.log_result("市场情绪分析", True, "成功")
            else:
                self.log_result("市场情绪分析", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("市场情绪分析", False, str(e)[:150])
    
    def test_extra_fundamental(self):
        """测试：基本面分析"""
        try:
            stock_select = self.driver.find_element(By.ID, "extra-stock-selector")
            options = stock_select.find_elements(By.TAG_NAME, "option")
            if len(options) > 0:
                options[0].click()
            time.sleep(0.5)
            
            fund_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '基本面指标分析')]")
            fund_btn.click()
            
            wait = WebDriverWait(self.driver, 30)
            result = wait.until(EC.presence_of_element_located((By.ID, "extra-result")))
            time.sleep(3)
            
            result_text = result.text
            if "成功" in result_text or "基本面" in result_text:
                self.log_result("基本面分析", True, "成功")
            else:
                self.log_result("基本面分析", False, f"结果: {result_text[:100]}")
        except Exception as e:
            self.log_result("基本面分析", False, str(e)[:150])
    
    def test_tab_switching(self):
        """测试6: Tab切换功能"""
        try:
            tabs = self.driver.find_elements(By.CLASS_NAME, "tab-button")
            assert len(tabs) == 5
            
            for tab in tabs:
                tab.click()
                time.sleep(0.5)
                class_attr = tab.get_attribute("class")
                assert class_attr and "active" in class_attr
            
            self.log_result("Tab切换功能", True, f"成功切换{len(tabs)}个Tab")
        except Exception as e:
            self.log_result("Tab切换功能", False, str(e))
    
    def generate_report(self):
        """生成测试报告"""
        print("\n" + "="*60)
        print("金融量化分析系统 - Selenium自动化测试报告")
        print("开发者：徐振权（20232131071）")
        print("="*60)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r['status'])
        failed = total - passed
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        print(f"\n【测试概况】")
        print(f"总测试项: {total}")
        print(f"通过: {passed}")
        print(f"失败: {failed}")
        print(f"通过率: {pass_rate:.1f}%")
        
        print(f"\n【详细结果】")
        for i, result in enumerate(self.test_results, 1):
            status = "✅" if result['status'] else "❌"
            print(f"{i}. {status} {result['name']}")
            if result['message']:
                print(f"   {result['message']}")
        
        print("\n" + "="*60)
        
        if pass_rate == 100:
            print("【结论】：所有测试通过，系统功能正常 ✅")
        else:
            print(f"【结论】：存在{failed}项失败，需要修复 ⚠️")
        print("="*60 + "\n")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("开始执行自动化测试...\n")
        
        # 1. 基础测试
        self.test_page_load()
        self.test_data_fetch()
        
        # 检查数据获取是否成功
        data_success = any(r['name'] == '数据获取功能' and r['status'] for r in self.test_results)
        
        if data_success:
            print("\n数据获取成功，继续测试...\n")
            
            # 2. 可视化模块（3项）
            self.test_visualization_kline()
            self.test_visualization_close()
            self.test_visualization_volume()
            
            # 3. 指标计算模块（4项）
            self.test_indicator_ma()
            self.test_indicator_macd()
            self.test_indicator_rsi()
            self.test_indicator_volatility()
            
            # 4. 策略回测模块（6项）
            self.test_strategy_double_ma()
            self.test_strategy_rsi()
            self.test_strategy_bollinger()
            self.test_strategy_nine_yang()
            self.test_strategy_sideways()
            self.test_strategy_visualization()
            
            # 5. 拓展分析模块（3项）
            self.test_extra_correlation()
            self.test_extra_sentiment()
            self.test_extra_fundamental()
        else:
            print("\n⚠️ 数据获取失败，跳过后续测试\n")
            # 跳过所有后续测试
            skip_tests = [
                "K线图生成", "收盘价走势图", "成交量柱状图",
                "移动均线计算", "MACD计算", "RSI计算", "波动率计算",
                "双均线策略", "RSI策略", "布林带策略", "九阳神功策略", "独立横盘策略", "策略可视化",
                "相关性分析", "市场情绪分析", "基本面分析"
            ]
            for test in skip_tests:
                self.log_result(test, False, "跳过：数据未加载")
        
        # 6. Tab切换测试
        self.test_tab_switching()
        
        self.generate_report()
    
    def cleanup(self):
        """清理资源"""
        time.sleep(2)
        self.driver.quit()
        print("测试完成，浏览器已关闭")


if __name__ == "__main__":
    # 使用说明：
    # 1. 先启动Flask应用: python app.py
    # 2. 再运行测试: python test_selenium.py
    
    # 检查Flask是否运行
    import urllib.request
    try:
        response = urllib.request.urlopen('http://127.0.0.1:5000', timeout=2)
        print("✅ Flask应用正在运行\n")
    except:
        print("❌ 错误：Flask应用未运行！")
        print("请先运行: python app.py")
        print("然后再执行测试\n")
        exit(1)
    
    tester = FinancialSystemTest()
    try:
        tester.run_all_tests()
    finally:
        tester.cleanup()
