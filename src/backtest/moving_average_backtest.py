"""
移动平均线策略回测示例

使用合成数据测试移动平均线策略的表现
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import sys
import os

# 添加src目录到路径，以便正确导入模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from strategy.examples.moving_average import MovingAverageStrategy
from backtest.engine import BacktestEngine
from backtest.report import BacktestReport


def generate_sample_data(start_date: str = "2022-01-01", periods: int = 1000) -> pd.DataFrame:
    """
    生成示例数据用于回测
    
    Args:
        start_date: 开始日期
        periods: 数据点数量
        
    Returns:
        包含OHLCV数据的DataFrame
    """
    dates = pd.date_range(start=start_date, periods=periods, freq='D')
    
    # 生成趋势加噪声的价格数据
    trend = np.linspace(50, 100, periods)
    noise = np.random.normal(0, 2, periods)
    # 加入一些波动和趋势变化
    price_changes = np.random.normal(0, 1.5, periods)
    prices = [trend[0] + noise[0]]
    
    for i in range(1, periods):
        # 添加随机波动
        next_price = prices[-1] + price_changes[i]
        if next_price < 10:  # 防止价格为负
            next_price = prices[-1] + abs(price_changes[i])
        prices.append(next_price)
    
    # 生成OHLC数据
    open_prices = prices + np.random.normal(0, 0.5, len(prices))
    high_prices = np.maximum(open_prices, np.array(prices) + abs(np.random.normal(0, 1, len(prices))))
    low_prices = np.minimum(open_prices, np.array(prices) - abs(np.random.normal(0, 1, len(prices))))
    close_prices = np.array(prices)
    
    # 计算成交量（与价格变化相关）
    volume = np.random.normal(1000000, 200000, len(prices))
    volume = np.abs(volume)  # 确保为正数
    
    df = pd.DataFrame({
        'Open': open_prices,
        'High': high_prices,
        'Low': low_prices,
        'Close': close_prices,
        'Volume': volume
    }, index=dates)
    
    return df


def run_moving_average_backtest():
    """
    运行移动平均线策略回测
    """
    print("Generating sample data...")
    data = generate_sample_data(periods=1000)
    
    print("Initializing backtest engine...")
    engine = BacktestEngine(initial_capital=100000, commission=0.001, slippage=0.0005)
    
    print("Setting up strategy...")
    strategy = MovingAverageStrategy(short_window=20, long_window=50)
    
    engine.set_data(data)
    engine.set_strategy(strategy)
    
    print("Running backtest...")
    results = engine.run()
    
    print("Generating report...")
    report = BacktestReport(
        results=results,
        signals=engine.signals,
        trades=engine.trades_history,
        portfolio_values=engine.portfolio_values
    )
    
    print("\n" + report.generate_report())
    
    # 绘制图表
    fig1 = report.plot_performance()
    fig2 = report.plot_signals_with_data(data)
    
    plt.show()
    
    return results, engine


if __name__ == "__main__":
    results, engine = run_moving_average_backtest()