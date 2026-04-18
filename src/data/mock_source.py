"""
模拟数据源实现
用于测试和开发目的
"""
from typing import Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from .fetcher import DataSource
from utils.logger import get_logger

logger = get_logger(__name__)


class MockDataSource:
    """
    模拟数据源实现
    用于测试和开发目的，生成模拟的股票数据
    """
    
    def fetch_data(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        生成模拟的股票数据
        """
        try:
            logger.info(f"生成模拟数据: {symbol}, 周期: {period}, 间隔: {interval}")
            
            # 解析周期
            days_map = {
                '1d': 1,
                '5d': 5,
                '1mo': 30,
                '3mo': 90,
                '6mo': 180,
                '1y': 365,
                '2y': 730,
                '5y': 1825,
                '10y': 3650,
                'ytd': 365,  # 简化处理
                'max': 3650   # 假设最多10年
            }
            
            days = days_map.get(period, 365)  # 默认一年
            
            # 根据间隔调整日期数量
            if interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
                # 分钟级数据，转换为分钟数
                multiplier = {'1m': 1, '2m': 2, '5m': 5, '15m': 15, '30m': 30, '60m': 60, '90m': 90}
                minutes = days * 24 * 60 // multiplier.get(interval, 1)
                dates = [datetime.now() - timedelta(minutes=i) for i in range(minutes-1, -1, -1)]
            elif interval in ['1d', '5d', '1wk', '1mo', '3mo']:
                # 日级及以上数据
                if interval == '1d':
                    date_range = days
                elif interval == '5d':
                    date_range = days // 5
                elif interval == '1wk':
                    date_range = days // 7
                elif interval == '1mo':
                    date_range = days // 30
                elif interval == '3mo':
                    date_range = days // 90
                else:
                    date_range = days  # 默认按天
                
                dates = [datetime.now() - timedelta(days=i) for i in range(date_range-1, -1, -1)]
            else:
                # 默认按天
                dates = [datetime.now() - timedelta(days=i) for i in range(days-1, -1, -1)]
            
            n = len(dates)
            if n == 0:
                return None
            
            # 生成模拟价格数据
            np.random.seed(hash(symbol) % 2**32)  # 基于符号的种子，确保每次结果一致
            base_price = 100 + hash(symbol) % 100  # 基础价格，基于符号变化
            
            # 生成随机游走价格序列
            returns = np.random.normal(0.0005, 0.02, n)  # 日收益率，均值0.05%，标准差2%
            prices = [base_price]
            
            for r in returns[1:]:
                prices.append(prices[-1] * (1 + r))
            
            # 确保高低价在合理范围内
            high = [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices]
            low = [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices]
            open_prices = [base_price] + [prices[i-1] for i in range(1, n)]
            
            # 创建 DataFrame
            df = pd.DataFrame({
                'Open': open_prices,
                'High': high,
                'Low': low,
                'Close': prices,
                'Volume': np.random.randint(1000000, 5000000, n)  # 随机成交量
            }, index=dates)
            
            df.index.name = 'Date'
            
            logger.info(f"成功生成 {len(df)} 条模拟数据")
            return df
            
        except Exception as e:
            logger.error(f"生成模拟数据失败: {e}")
            return None
