"""
策略基类
定义所有策略需要实现的接口
"""

from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseStrategy(ABC):
    """
    策略基类
    
    所有交易策略都应该继承此类并实现必要的抽象方法。
    
    Attributes:
        name: 策略名称
        params: 策略参数字典
        positions: 当前持仓
        trades: 交易历史
    """
    
    def __init__(self, name: str, **kwargs):
        """
        初始化策略
        
        Args:
            name: 策略名称
            **kwargs: 策略参数
        """
        self.name = name
        self.params = kwargs
        self.positions: Dict[str, float] = {}
        self.trades: List[Dict] = []
        logger.info(f"策略初始化: {name}")
    
    @abstractmethod
    def initialize(self) -> None:
        """
        策略初始化方法
        
        在策略开始运行前调用，用于设置初始状态、计算指标等。
        """
        pass
    
    @abstractmethod
    def on_data(self, data: pd.DataFrame) -> Dict:
        """
        处理新数据并生成交易信号
        
        Args:
            data: 市场数据 DataFrame，包含 OHLCV 等信息
        
        Returns:
            交易信号字典，格式为:
            {
                'action': 'buy' | 'sell' | 'hold',
                'quantity': int,  # 交易数量
                'symbol': str,    # 交易标的（可选）
            }
        """
        pass
    
    @abstractmethod
    def on_trade(self, trade: Dict) -> None:
        """
        处理成交回报
        
        Args:
            trade: 成交信息字典，包含价格、数量、方向等
        """
        pass
    
    def get_positions(self) -> Dict[str, float]:
        """获取当前持仓"""
        return self.positions.copy()
    
    def get_trades(self) -> List[Dict]:
        """获取交易历史"""
        return self.trades.copy()
    
    def update_position(self, symbol: str, quantity: float) -> None:
        """
        更新持仓
        
        Args:
            symbol: 股票代码
            quantity: 持仓数量（正数表示多头，负数表示空头）
        """
        if quantity == 0:
            self.positions.pop(symbol, None)
        else:
            self.positions[symbol] = quantity
    
    def reset(self) -> None:
        """重置策略状态"""
        self.positions.clear()
        self.trades.clear()
        logger.info(f"策略已重置: {self.name}")
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"
