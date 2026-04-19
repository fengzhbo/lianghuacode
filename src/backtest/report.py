"""
回测报告生成器

生成详细的回测报告，包括绩效指标、图表和交易分析。
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List
from datetime import datetime
import sys
import os

# 添加src目录到路径，以便正确导入模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.logger import get_logger

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

logger = get_logger(__name__)


class BacktestReport:
    """
    回测报告生成器
    
    生成详细的回测分析报告，包括图表和统计数据。
    """
    
    def __init__(self, results: Dict, signals: List[Dict], trades: List[Dict], portfolio_values: List[float]):
        """
        初始化报告生成器
        
        Args:
            results: 回测结果
            signals: 交易信号
            trades: 交易记录
            portfolio_values: 组合价值序列
        """
        self.results = results
        self.signals = signals
        self.trades = trades
        self.portfolio_values = portfolio_values
    
    def generate_report(self) -> str:
        """
        生成文本报告
        
        Returns:
            报告字符串
        """
        report = []
        report.append("="*60)
        report.append("回测报告")
        report.append("="*60)
        
        # 基础统计
        report.append(f"初始资金: ¥{self.results['initial_capital']:,.2f}")
        report.append(f"最终资金: ¥{self.results['final_capital']:,.2f}")
        report.append(f"总收益: {self.results['total_return']*100:.2f}%")
        report.append(f"收益金额: ¥{self.results['final_capital'] - self.results['initial_capital']:,.2f}")
        report.append("")
        
        # 交易统计
        report.append("交易统计:")
        report.append(f"交易信号总数: {self.results['signals']}")
        report.append(f"买入信号: {self.results['buy_signals']}")
        report.append(f"卖出信号: {self.results['sell_signals']}")
        report.append(f"总交易次数: {self.results['total_trades']}")
        report.append(f"盈利交易: {self.results['winning_trades']}")
        report.append(f"亏损交易: {self.results['losing_trades']}")
        report.append(f"胜率: {self.results['win_rate']*100:.2f}%")
        report.append("")
        
        # 风险指标
        report.append("风险指标:")
        report.append(f"最大回撤: {self.results['max_drawdown']*100:.2f}%")
        report.append(f"夏普比率: {self.results['sharpe_ratio']:.2f}")
        report.append("")
        
        # 总结
        report.append("总结:")
        report.append(f"策略表现{'良好' if self.results['total_return'] > 0 else '不佳'}")
        report.append(f"胜率{'较高' if self.results['win_rate'] > 0.5 else '较低'}")
        report.append(f"最大回撤{'可控' if self.results['max_drawdown'] < 0.2 else '较大'}")
        
        return "\n".join(report)
    
    def plot_performance(self, data: pd.DataFrame = None) -> plt.Figure:
        """
        绘制绩效图表
        
        Args:
            data: 原始数据，用于标记交易信号
            
        Returns:
            图表对象
        """
        fig, axes = plt.subplots(2, 1, figsize=(12, 10))
        
        # 组合价值曲线
        ax1 = axes[0]
        dates = list(range(len(self.portfolio_values)))
        ax1.plot(dates, self.portfolio_values, label='组合价值', color='blue')
        ax1.set_title('组合价值变化')
        ax1.set_ylabel('价值 (¥)')
        ax1.legend()
        ax1.grid(True)
        
        # 收益率曲线
        ax2 = axes[1]
        returns = np.diff([self.results['initial_capital']] + self.portfolio_values) / np.array([self.results['initial_capital']] + self.portfolio_values[:-1])
        cumulative_returns = np.cumsum(returns)
        ax2.plot(dates, cumulative_returns, label='累计收益率', color='green')
        ax2.set_title('累计收益率')
        ax2.set_xlabel('时间步')
        ax2.set_ylabel('收益率')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        return fig
    
    def plot_signals_with_data(self, data: pd.DataFrame) -> plt.Figure:
        """
        绘制带交易信号的价格图表
        
        Args:
            data: 原始价格数据
            
        Returns:
            图表对象
        """
        fig, ax = plt.subplots(figsize=(15, 8))
        
        # 绘制价格
        ax.plot(data.index, data['Close'], label='收盘价', color='black', linewidth=1)
        
        # 标记买入信号
        buy_signals = [s for s in self.signals if s['action'] == 'buy']
        if buy_signals:
            buy_dates = [s['datetime'] for s in buy_signals]
            buy_prices = [s['price'] for s in buy_signals]
            ax.scatter(buy_dates, buy_prices, marker='^', color='green', s=100, label='买入信号', zorder=5)
        
        # 标记卖出信号
        sell_signals = [s for s in self.signals if s['action'] == 'sell']
        if sell_signals:
            sell_dates = [s['datetime'] for s in sell_signals]
            sell_prices = [s['price'] for s in sell_signals]
            ax.scatter(sell_dates, sell_prices, marker='v', color='red', s=100, label='卖出信号', zorder=5)
        
        ax.set_title('价格走势与交易信号')
        ax.set_xlabel('日期')
        ax.set_ylabel('价格')
        ax.legend()
        ax.grid(True)
        
        # 旋转x轴标签
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        return fig