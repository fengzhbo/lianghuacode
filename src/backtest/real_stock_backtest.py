"""
使用真实TDX数据进行移动平均线策略回测

该脚本使用真实的通达信数据对特定股票进行回测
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
from data.tongxin_source import TongXinDataSource


def run_real_stock_backtest(stock_code: str = "000001", data_dir: str = None):
    """
    使用真实股票数据运行移动平均线策略回测
    
    Args:
        stock_code: 股票代码
        data_dir: TDX数据目录路径
    """
    print(f"正在加载股票 {stock_code} 的真实数据...")
    
    # 初始化TDX数据源
    data_source = TongXinDataSource(data_dir=data_dir)
    
    # 获取股票数据
    data = data_source.fetch_data(stock_code, period="2y")  # 获取2年数据
    
    if data is None or data.empty:
        print(f"未能获取到股票 {stock_code} 的数据，请检查数据源和股票代码")
        return None, None
    
    print(f"成功获取 {len(data)} 条数据记录")
    print(f"数据时间范围: {data.index.min()} 到 {data.index.max()}")
    
    # 初始化回测引擎
    print("初始化回测引擎...")
    engine = BacktestEngine(initial_capital=100000, commission=0.001, slippage=0.0005)
    
    # 设置策略
    print("设置移动平均线策略...")
    strategy = MovingAverageStrategy(short_window=5, long_window=20)
    
    engine.set_data(data)
    engine.set_strategy(strategy)
    
    # 运行回测
    print("开始回测...")
    results = engine.run()
    
    # 生成报告
    print("生成回测报告...")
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
    # 使用平安银行(000001)作为示例
    # 如果您有自定义TDX数据目录，请替换下面的路径
    tdx_data_dir = "/mnt/d/new_tdx64/vipdoc/"  # 默认路径
    
    # 如果您有自定义路径，请取消注释并修改
    # tdx_data_dir = "/your/custom/path/to/tdx/vipdoc/"
    
    results, engine = run_real_stock_backtest(
        stock_code="000001",  # 平安银行
        data_dir=tdx_data_dir
    )