"""
数据获取模块
支持从多种数据源获取金融数据
"""

import yfinance as yf
import pandas as pd
from typing import Optional, List, Dict, Protocol
from pathlib import Path
from utils.logger import get_logger
import time
from yfinance.exceptions import YFRateLimitError

logger = get_logger(__name__)


class DataSource(Protocol):
    """
    数据源协议，定义了数据源的基本接口
    """
    def fetch_data(
        self, 
        symbol: str, 
        period: str = "1y", 
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        获取股票数据
        
        Args:
            symbol: 股票代码
            period: 时间周期
            interval: 数据间隔
            
        Returns:
            DataFrame 或 None
        """
        ...


class YahooFinanceSource:
    """
    Yahoo Finance 数据源实现
    """
    
    def __init__(self, max_retries: int = 5, retry_delay: float = 3.0):
        self.max_retries = max_retries
        self.retry_delay = retry_delay

    def fetch_data(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        从 Yahoo Finance 获取数据，带重试机制
        """
        last_exception = None
        
        for attempt in range(1, self.max_retries + 1):
            try:
                stock = yf.Ticker(symbol)
                
                # 在每次重试前添加一个小延迟，避免立即再次请求
                if attempt > 1:
                    logger.info(f"重试前等待片刻...")
                    time.sleep(2.0)
                
                df = stock.history(period=period, interval=interval)
                return df
                
            except YFRateLimitError as e:
                last_exception = e
                if attempt < self.max_retries:
                    # 指数退避：3s, 6s, 12s, 24s, 48s...
                    wait_time = self.retry_delay * (2 ** (attempt - 1))
                    logger.warning(
                        f"Yahoo Finance API 遇到限流（尝试 {attempt}/{self.max_retries}），"
                        f"等待 {wait_time:.1f} 秒后重试..."
                    )
                    time.sleep(wait_time)
                else:
                    logger.error(
                        f"Yahoo Finance API 达到最大重试次数 ({self.max_retries})，"
                        f"仍然被限流。建议稍后再试。"
                    )
                    
            except Exception as e:
                # 其他异常直接抛出，不重试
                raise e
        
        return None


class DataFetcher:
    """
    数据获取器
    
    支持从多种数据源获取股票、ETF、指数等金融数据。
    提供数据缓存功能以避免重复下载。
    
    Attributes:
        cache_enabled: 是否启用缓存
        cache_dir: 缓存目录路径
        sources: 可用的数据源列表
    """
    
    def __init__(
        self,
        cache_enabled: bool = True,
        cache_dir: str = "./data/cache",
        max_retries: int = 5,
        retry_delay: float = 3.0,
        use_local_data_first: bool = True,  # 是否优先使用本地数据源
    ):
        """
        初始化数据获取器
        
        Args:
            cache_enabled: 是否启用缓存
            cache_dir: 缓存目录
            max_retries: 最大重试次数（应对限流），默认5次
            retry_delay: 初始重试延迟（秒），使用指数退避，默认3秒
            use_local_data_first: 是否优先使用本地数据源（如通达信）
        """
        self.cache_enabled = cache_enabled
        self.cache_dir = Path(cache_dir)
        self.sources: List[DataSource] = []
        
        # 根据配置添加数据源
        if use_local_data_first:
            # 首先尝试添加本地数据源
            self._add_local_sources()
        
        # 添加远程数据源
        self._add_remote_sources(max_retries, retry_delay)
        
        if cache_enabled:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"数据获取器初始化完成，缓存目录: {self.cache_dir}，数据源数量: {len(self.sources)}")
        else:
            logger.info(f"数据获取器初始化完成（缓存已禁用），数据源数量: {len(self.sources)}")

    def _add_local_sources(self):
        """
        添加本地数据源（如通达信）
        """
        try:
            # 尝试添加通达信数据源
            from .tongxin_source import TongXinDataSource
            tongxin_source = TongXinDataSource()
            self.add_source(tongxin_source)
            logger.info("已添加通达信数据源（本地）")
        except ImportError:
            logger.warning("无法导入通达信数据源模块")
        except Exception as e:
            logger.warning(f"初始化通达信数据源失败: {e}")

    def _add_remote_sources(self, max_retries: int, retry_delay: float):
        """
        添加远程数据源（如Yahoo Finance）
        """
        # 注意：根据用户需求，暂时不添加Yahoo Finance数据源
        # 如果需要可以通过 add_source 方法手动添加
        logger.info("远程数据源已禁用（按用户需求）")

    def add_source(self, source: DataSource):
        """
        添加数据源
        
        Args:
            source: 数据源实例
        """
        self.sources.append(source)
        logger.info(f"已添加数据源: {type(source).__name__}")

    def fetch_stock_data(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d",
    ) -> Optional[pd.DataFrame]:
        """
        获取单只股票的历史数据
        
        依次尝试各个数据源，直到获取到数据
        
        Args:
            symbol: 股票代码（如 'AAPL', 'MSFT', '600519.SS'）
            period: 时间周期
                - 有效值: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
            interval: 数据间隔
                - 有效值: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
        
        Returns:
            DataFrame 包含 OHLCV 数据，索引为 datetime
            列包括: Open, High, Low, Close, Volume, Dividends, Stock Splits
            如果获取失败返回 None
        
        Examples:
            >>> fetcher = DataFetcher()
            >>> df = fetcher.fetch_stock_data('AAPL', period='6mo')
            >>> print(df.head())
        """
        try:
            logger.info(f"获取股票数据: {symbol}, 周期: {period}, 间隔: {interval}")
            
            # 检查缓存
            if self.cache_enabled:
                cache_file = self._get_cache_path(symbol, period, interval)
                if cache_file.exists():
                    logger.info(f"从缓存加载: {cache_file}")
                    return pd.read_pickle(cache_file)
            
            # 依次尝试各个数据源
            df = None
            for i, source in enumerate(self.sources):
                logger.info(f"正在使用第 {i+1} 个数据源: {type(source).__name__}")
                try:
                    df = source.fetch_data(symbol, period, interval)
                    if df is not None and not df.empty:
                        logger.info(f"从 {type(source).__name__} 成功获取数据")
                        
                        # 检查是否需要缓存此数据源的数据
                        should_cache = self._should_cache_source(source)
                        
                        if should_cache and self.cache_enabled:
                            # 保存到缓存
                            cache_file = self._get_cache_path(symbol, period, interval)
                            df.to_pickle(cache_file)
                            logger.info(f"数据已缓存到: {cache_file}")
                        
                        break
                    else:
                        logger.warning(f"{type(source).__name__} 未返回有效数据，尝试下一个数据源")
                except Exception as e:
                    logger.warning(f"{type(source).__name__} 获取失败: {e}，尝试下一个数据源")
                    continue
            
            if df is None or df.empty:
                logger.warning(f"所有数据源都无法获取 {symbol} 的数据")
                return None
            
            logger.info(f"成功获取 {len(df)} 条数据")
            return df
        
        except Exception as e:
            logger.error(f"获取数据失败 [{symbol}]: {e}", exc_info=True)
            return None

    def _should_cache_source(self, source: DataSource) -> bool:
        """
        判断是否应该缓存某个数据源的数据
        
        Args:
            source: 数据源对象
            
        Returns:
            是否应该缓存
        """
        source_type_name = type(source).__name__
        
        # Mock 和 TongXin 数据源不缓存
        if 'Mock' in source_type_name or 'TongXin' in source_type_name:
            return False
        
        return True

    def _get_cache_path(self, symbol: str, period: str, interval: str) -> Path:
        """获取缓存文件路径"""
        return self.cache_dir / f"{symbol}_{period}_{interval}.pkl"

    def clear_cache(self, symbol: Optional[str] = None):
        """
        清除缓存
        
        Args:
            symbol: 如果指定，只清除该股票的缓存；否则清除所有缓存
        """
        if symbol is None:
            # 清除所有缓存
            for cache_file in self.cache_dir.glob("*.pkl"):
                cache_file.unlink()
            logger.info("已清除所有缓存")
        else:
            # 清除指定股票的缓存
            for cache_file in self.cache_dir.glob(f"{symbol}_*.pkl"):
                cache_file.unlink()
            logger.info(f"已清除 {symbol} 的缓存")

    @staticmethod
    def validate_symbol(symbol: str) -> bool:
        """
        验证股票代码格式
        
        Args:
            symbol: 股票代码
            
        Returns:
            是否为有效股票代码
        """
        if not symbol or len(symbol) == 0:
            return False
        
        # 股票代码长度一般不超过20个字符
        if len(symbol) > 20:
            return False
        
        # 基本格式检查（字母数字和点号）
        return all(c.isalnum() or c == '.' for c in symbol)
