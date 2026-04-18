"""
Alpha Vantage 数据源实现
"""
from typing import Optional
import pandas as pd
from .fetcher import DataSource
from utils.logger import get_logger
import os

logger = get_logger(__name__)


class AlphaVantageSource:
    """
    Alpha Vantage 数据源实现
    需要 API 密钥才能使用
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ALPHA_VANTAGE_API_KEY')
        if not self.api_key:
            logger.warning("未设置 Alpha Vantage API 密钥，此数据源将无法工作")
        
        try:
            import alpha_vantage
            self.enabled = True
        except ImportError:
            logger.warning("未安装 alpha_vantage 库，此数据源将无法工作")
            self.enabled = False

    def fetch_data(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        从 Alpha Vantage 获取数据
        """
        if not self.enabled:
            logger.error("Alpha Vantage 数据源未启用，请安装依赖并设置 API 密钥")
            return None
            
        if not self.api_key:
            logger.error("未设置 Alpha Vantage API 密钥")
            return None
        
        try:
            from alpha_vantage.timeseries import TimeSeries
            
            ts = TimeSeries(key=self.api_key, output_format='pandas')
            
            # 根据 interval 选择相应的 API 方法
            if interval in ['1min', '5min', '15min', '30min', '60min']:
                # 获取分钟级数据
                data, meta_data = ts.get_intraday(symbol=symbol, interval=interval, outputsize='full')
            else:
                # 获取每日数据
                data, meta_data = ts.get_daily(symbol=symbol, outputsize='full')
            
            # 重命名列以匹配标准格式
            data.rename(columns={
                '1. open': 'Open',
                '2. high': 'High', 
                '3. low': 'Low',
                '4. close': 'Close',
                '5. volume': 'Volume'
            }, inplace=True)
            
            # 如果是分钟级数据，需要根据 period 过滤
            if interval in ['1min', '5min', '15min', '30min', '60min']:
                # 对于分钟级数据，我们取最近的 period 的数据
                if period == '1d':
                    data = data.tail(390)  # 美股每天约390分钟交易时间
                elif period == '5d':
                    data = data.tail(390 * 5)
                elif period == '1mo':
                    data = data.tail(390 * 22)  # 月度大约22个交易日
                # 其他 period 可以类似处理
            
            return data
            
        except Exception as e:
            logger.error(f"从 Alpha Vantage 获取 {symbol} 数据失败: {e}")
            return None
