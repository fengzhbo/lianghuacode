"""
移动平均线策略示例

这是一个经典的趋势跟踪策略：
- 当短期均线上穿长期均线（金叉）时买入
- 当短期均线下穿长期均线（死叉）时卖出
"""

from typing import Dict

import pandas as pd
from strategy.base import BaseStrategy
from utils.logger import get_logger

logger = get_logger(__name__)


class MovingAverageStrategy(BaseStrategy):
    """
    移动平均线交叉策略
    
    基于两条移动平均线的交叉信号进行交易。
    
    Args:
        short_window: 短期均线窗口（默认20）
        long_window: 长期均线窗口（默认50）
    
    Examples:
        >>> strategy = MovingAverageStrategy(short_window=10, long_window=30)
        >>> strategy.initialize()
        >>> signal = strategy.on_data(df)
    """
    
    def __init__(self, short_window: int = 20, long_window: int = 50, **kwargs):
        super().__init__(name="MovingAverage", **kwargs)
        self.short_window = short_window
        self.long_window = long_window
        self.last_signal = "hold"
    
    def initialize(self) -> None:
        """策略初始化"""
        logger.info(
            f"移动平均线策略初始化: 短期={self.short_window}, 长期={self.long_window}"
        )
    
    def on_data(self, data: pd.DataFrame) -> Dict:
        """
        处理数据并生成交易信号
        
        Args:
            data: 包含 Close 价格的 DataFrame
        
        Returns:
            交易信号字典
        """
        # 检查数据长度
        if len(data) < self.long_window:
            logger.debug(f"数据不足，需要至少 {self.long_window} 条")
            return {"action": "hold", "quantity": 0}
        
        # 计算移动平均线
        close_prices = data["Close"]
        short_ma = close_prices.rolling(window=self.short_window).mean()
        long_ma = close_prices.rolling(window=self.long_window).mean()
        
        # 获取当前和前一个时刻的均线值
        current_short = short_ma.iloc[-1]
        current_long = long_ma.iloc[-1]
        prev_short = short_ma.iloc[-2]
        prev_long = long_ma.iloc[-2]
        
        # 检测交叉信号
        signal = {"action": "hold", "quantity": 0}
        
        # 金叉：短期均线上穿长期均线
        if prev_short <= prev_long and current_short > current_long:
            signal = {"action": "buy", "quantity": 100}
            logger.info("📈 检测到金叉，发出买入信号")
            self.last_signal = "buy"
        
        # 死叉：短期均线下穿长期均线
        elif prev_short >= prev_long and current_short < current_long:
            signal = {"action": "sell", "quantity": 100}
            logger.info("📉 检测到死叉，发出卖出信号")
            self.last_signal = "sell"
        
        else:
            logger.debug(
                f"无交叉信号 - 短期MA: {current_short:.2f}, 长期MA: {current_long:.2f}"
            )
        
        return signal
    
    def on_trade(self, trade: Dict) -> None:
        """
        处理成交回报
        
        Args:
            trade: 成交信息
        """
        self.trades.append(trade)
        
        # 更新持仓
        symbol = trade.get("symbol", "UNKNOWN")
        quantity = trade.get("quantity", 0)
        side = trade.get("side", "buy")  # 'buy' or 'sell'
        
        if side == "buy":
            current_pos = self.positions.get(symbol, 0)
            self.positions[symbol] = current_pos + quantity
        elif side == "sell":
            current_pos = self.positions.get(symbol, 0)
            self.positions[symbol] = current_pos - quantity
        
        logger.info(f"成交处理: {trade}, 当前持仓: {self.positions}")
