"""
回测引擎

实现完整的回测框架，包括资金管理、订单执行和绩效评估等功能。
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import sys
import os

# 添加src目录到路径，以便正确导入模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from strategy.base import BaseStrategy
from utils.logger import get_logger

logger = get_logger(__name__)


class BacktestEngine:
    """
    回测引擎
    
    支持策略回测，包括资金管理、订单执行和绩效评估。
    
    Attributes:
        initial_capital: 初始资金
        data: 回测数据
        strategy: 交易策略
        commission: 佣金费率
        slippage: 滑点
    """
    
    def __init__(
        self,
        initial_capital: float = 100000,
        commission: float = 0.001,  # 0.1% 佣金
        slippage: float = 0.0005,   # 0.05% 滑点
        **kwargs
    ):
        """
        初始化回测引擎
        
        Args:
            initial_capital: 初始资金
            commission: 佣金费率
            slippage: 滑点
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.data = None
        self.strategy = None
        self.broker = Broker(initial_capital, commission, slippage)
        
        # 回测结果
        self.results = {}
        self.trades_history = []
        self.portfolio_values = []
        self.signals = []
    
    def set_data(self, data: pd.DataFrame) -> None:
        """
        设置回测数据
        
        Args:
            data: 包含 OHLCV 的 DataFrame
        """
        self.data = data.copy()
        logger.info(f"数据设置完成，共 {len(data)} 条记录")
    
    def set_strategy(self, strategy: BaseStrategy) -> None:
        """
        设置交易策略
        
        Args:
            strategy: 交易策略实例
        """
        self.strategy = strategy
        strategy.initialize()
        logger.info(f"策略设置完成: {strategy.name}")
    
    def run(self) -> Dict:
        """
        运行回测
        
        Returns:
            回测结果字典
        """
        if self.data is None or self.strategy is None:
            raise ValueError("请先设置数据和策略")
        
        logger.info("开始回测...")
        self.broker.reset()
        
        # 初始化变量
        portfolio_value = self.initial_capital
        self.portfolio_values = []
        self.signals = []
        self.trades_history = []
        
        # 遍历数据
        for i in range(len(self.data)):
            # 获取当前时段数据
            current_data = self.data.iloc[:i+1].copy()
            
            # 策略生成信号
            signal = self.strategy.on_data(current_data)
            
            # 记录信号
            if signal['action'] != 'hold':
                signal_record = {
                    'datetime': self.data.index[i],
                    'action': signal['action'],
                    'price': self.data['Close'].iloc[i],
                    'quantity': signal['quantity']
                }
                self.signals.append(signal_record)
            
            # 执行交易
            if signal['action'] in ['buy', 'sell']:
                order = {
                    'datetime': self.data.index[i],
                    'action': signal['action'],
                    'symbol': 'STOCK',
                    'quantity': signal['quantity'],
                    'price': self.data['Close'].iloc[i]  # 简单使用收盘价
                }
                
                # 处理订单
                filled_order = self.broker.process_order(order)
                
                if filled_order:
                    # 更新策略持仓
                    self.strategy.on_trade({
                        'datetime': filled_order['datetime'],
                        'symbol': filled_order['symbol'],
                        'side': filled_order['action'],
                        'quantity': filled_order['quantity'],
                        'price': filled_order['price']
                    })
                    
                    # 记录成交
                    self.trades_history.append(filled_order)
            
            # 记录组合价值
            current_price = self.data['Close'].iloc[i]
            portfolio_value = self.broker.get_portfolio_value(current_price)
            self.portfolio_values.append(portfolio_value)
        
        # 计算最终结果
        self.calculate_results()
        logger.info("回测完成")
        
        return self.results
    
    def calculate_results(self) -> None:
        """
        计算回测结果
        """
        if not self.portfolio_values:
            return
        
        portfolio_values = np.array(self.portfolio_values)
        returns = np.diff(portfolio_values) / portfolio_values[:-1]
        
        total_return = (portfolio_values[-1] - self.initial_capital) / self.initial_capital
        total_trades = len(self.trades_history)
        win_trades = 0
        profit = 0
        
        # 计算交易胜率
        buy_signals = [t for t in self.trades_history if t['action'] == 'buy']
        sell_signals = [t for t in self.trades_history if t['action'] == 'sell']
        
        # 配对买卖交易来计算盈利
        position = 0  # 持仓数量
        avg_buy_price = 0  # 平均买入价
        wins = 0  # 赢利次数
        losses = 0  # 亏损次数
        
        for trade in self.trades_history:
            if trade['action'] == 'buy':
                # 计算平均买入价
                total_qty = position + trade['quantity']
                if position > 0:
                    avg_buy_price = (avg_buy_price * position + trade['price'] * trade['quantity']) / total_qty
                else:
                    avg_buy_price = trade['price']
                position += trade['quantity']
            elif trade['action'] == 'sell' and position > 0:
                # 计算卖出收益
                sold_qty = min(position, trade['quantity'])
                pnl = (trade['price'] - avg_buy_price) * sold_qty
                
                if pnl > 0:
                    wins += 1
                elif pnl < 0:
                    losses += 1
                
                position -= sold_qty
                
                # 如果全部卖出，重新计算平均买入价
                if position == 0:
                    avg_buy_price = 0
                else:
                    # 减去已卖出部分的成本
                    remaining_cost = avg_buy_price * position
                    avg_buy_price = remaining_cost / position
        
        win_rate = wins / (wins + losses) if (wins + losses) > 0 else 0
        
        # 计算最大回撤
        peak = portfolio_values[0]
        max_drawdown = 0
        for value in portfolio_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        # 计算夏普比率
        risk_free_rate = 0.03  # 3% 无风险收益率
        excess_returns = returns - risk_free_rate / 252  # 假设252个交易日
        if np.std(excess_returns) != 0:
            sharpe_ratio = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
        else:
            sharpe_ratio = 0
        
        self.results = {
            'initial_capital': self.initial_capital,
            'final_capital': float(portfolio_values[-1]),
            'total_return': total_return,
            'total_trades': total_trades,
            'winning_trades': wins,
            'losing_trades': losses,
            'win_rate': win_rate,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'signals': len(self.signals),
            'buy_signals': len([s for s in self.signals if s['action'] == 'buy']),
            'sell_signals': len([s for s in self.signals if s['action'] == 'sell'])
        }


class Broker:
    """
    模拟券商类，处理订单执行和资金管理
    """
    
    def __init__(self, initial_capital: float, commission: float, slippage: float):
        """
        初始化模拟券商
        
        Args:
            initial_capital: 初始资金
            commission: 佣金费率
            slippage: 滑点
        """
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions = {}  # 持仓 {'symbol': {'quantity': qty, 'avg_price': price}}
        self.commission = commission
        self.slippage = slippage
        self.total_commission = 0
    
    def reset(self):
        """重置券商状态"""
        self.cash = self.initial_capital
        self.positions = {}
        self.total_commission = 0
    
    def process_order(self, order: Dict) -> Optional[Dict]:
        """
        处理订单
        
        Args:
            order: 订单信息
            
        Returns:
            成交的订单信息，如果无法成交则返回None
        """
        symbol = order['symbol']
        action = order['action']
        quantity = order['quantity']
        price = order['price']
        
        # 应用滑点
        if action == 'buy':
            price *= (1 + self.slippage)
        elif action == 'sell':
            price *= (1 - self.slippage)
        
        cost = price * quantity
        
        # 计算佣金
        commission = cost * self.commission
        self.total_commission += commission
        
        if action == 'buy':
            if self.cash >= cost + commission:
                # 更新现金
                self.cash -= (cost + commission)
                
                # 更新持仓
                if symbol in self.positions:
                    # 已持有该股票，更新平均成本
                    old_pos = self.positions[symbol]
                    total_qty = old_pos['quantity'] + quantity
                    total_cost = old_pos['avg_price'] * old_pos['quantity'] + cost
                    avg_price = total_cost / total_qty
                    
                    self.positions[symbol] = {
                        'quantity': total_qty,
                        'avg_price': avg_price
                    }
                else:
                    self.positions[symbol] = {
                        'quantity': quantity,
                        'avg_price': price
                    }
                
                return {
                    'datetime': order['datetime'],
                    'symbol': symbol,
                    'action': 'buy',
                    'quantity': quantity,
                    'price': price,
                    'commission': commission
                }
            else:
                logger.warning(f"资金不足，无法买入 {symbol}: 需要 {cost + commission:.2f}, 只有 {self.cash:.2f}")
                return None
        elif action == 'sell':
            if symbol in self.positions and self.positions[symbol]['quantity'] >= quantity:
                # 更新现金
                self.cash += (cost - commission)
                
                # 更新持仓
                pos = self.positions[symbol]
                pos['quantity'] -= quantity
                
                if pos['quantity'] == 0:
                    del self.positions[symbol]
                
                return {
                    'datetime': order['datetime'],
                    'symbol': symbol,
                    'action': 'sell',
                    'quantity': quantity,
                    'price': price,
                    'commission': commission
                }
            else:
                logger.warning(f"持仓不足，无法卖出 {symbol}: 需要 {quantity}, 只有 {self.positions.get(symbol, {}).get('quantity', 0)}")
                return None
        
        return None
    
    def get_portfolio_value(self, current_price: float) -> float:
        """
        获取当前组合总价值
        
        Args:
            current_price: 当前价格（用于计算持仓价值）
            
        Returns:
            组合总价值
        """
        positions_value = 0
        for symbol, pos in self.positions.items():
            # 对于简单测试，我们假设所有持仓都是同一个股票
            positions_value += pos['quantity'] * current_price
        
        return self.cash + positions_value