"""
通达信数据源实现
支持从本地通达信日线数据文件获取A股数据
"""
import struct
import pandas as pd
from typing import Optional, List
from pathlib import Path
from datetime import datetime
import os
from .fetcher import DataSource
from utils.logger import get_logger

logger = get_logger(__name__)


class TongXinDataSource:
    """
    通达信数据源实现
    从本地通达信日线数据文件获取A股数据
    """
    
    def __init__(self, data_dir: Optional[str] = None):
        """
        初始化通达信数据源
        
        Args:
            data_dir: 通达信数据目录路径，如果为None则尝试从环境变量获取
        """
        # 默认通达信数据目录
        default_path = Path("/mnt/d/new_tdx64/vipdoc/")
        self.data_dir = Path(data_dir or os.getenv('TONGXIN_DATA_DIR', default_path))
        
        if not self.data_dir.exists():
            logger.warning(f"通达信数据目录不存在: {self.data_dir}")
    
    def fetch_data(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        从通达信数据文件获取股票数据
        
        Args:
            symbol: 股票代码 (例如: '000001' 或 '000001.SZ')
            period: 时间周期 (目前仅支持日线数据)
            interval: 数据间隔 (目前仅支持日线数据)
            
        Returns:
            DataFrame 或 None
        """
        try:
            # 标准化股票代码格式
            standardized_symbol = self._standardize_symbol(symbol)
            if not standardized_symbol:
                logger.error(f"无效的股票代码格式: {symbol}")
                return None
            
            # 生成通达信数据文件路径
            file_path = self._get_day_file_path(standardized_symbol)
            if not file_path.exists():
                logger.warning(f"通达信数据文件不存在: {file_path}")
                return None
            
            logger.info(f"正在读取通达信数据文件: {file_path}")
            
            # 解析日线数据文件
            data_records = self._parse_day_file(file_path)
            
            if not data_records:
                logger.warning(f"未从文件中解析到数据: {file_path}")
                return None
            
            # 转换为 DataFrame
            df = pd.DataFrame(data_records)
            
            # 设置日期为索引
            df.set_index('Date', inplace=True)
            
            # 根据 period 过滤数据
            filtered_df = self._filter_by_period(df, period)
            
            logger.info(f"成功解析 {len(filtered_df)} 条通达信数据记录")
            return filtered_df
            
        except Exception as e:
            logger.error(f"从通达信获取 {symbol} 数据失败: {e}")
            return None
    
    def _standardize_symbol(self, symbol: str) -> Optional[str]:
        """
        标准化股票代码格式
        
        通达信使用纯数字代码：
        - 深圳市场: 000xxx, 001xxx, 002xxx, 300xxx, 301xxx
        - 上海市场: 600xxx, 601xxx, 603xxx, 688xxx, 689xxx
        
        Args:
            symbol: 输入的股票代码 (如 '000001.SZ', '600000.SH', '000001')
            
        Returns:
            标准化的纯数字代码，如果无效则返回 None
        """
        # 移除可能的后缀
        if '.' in symbol:
            parts = symbol.split('.')
            code = parts[0]
            market = parts[1] if len(parts) > 1 else None
        else:
            code = symbol
            market = None
        
        # 如果代码不是6位数字，尝试补零
        if len(code) < 6 and code.isdigit():
            code = code.zfill(6)
        
        # 验证是否为纯数字
        if not code.isdigit():
            return None
        
        # 验证长度
        if len(code) != 6:
            return None
        
        # 对于A股，我们只关心数字代码
        return code
    
    def _get_day_file_path(self, symbol: str) -> Path:
        """
        获取对应股票的日线数据文件路径
        
        Args:
            symbol: 标准化的6位股票代码
            
        Returns:
            数据文件路径
        """
        # 根据股票代码确定市场和文件路径
        if symbol.startswith(('00', '30', '15', '16', '18')):  # 深圳市场
            sub_dir = 'sz'
            full_path = self.data_dir / sub_dir / 'lday' / f"sz{symbol}.day"
            if not full_path.exists():
                # 如果 lday 目录下没有，尝试直接在 sz 目录下
                alt_path = self.data_dir / sub_dir / f"{symbol}.day"
                return alt_path
            return full_path
        elif symbol.startswith(('60', '68', '51')):  # 上海市场
            sub_dir = 'sh'
            full_path = self.data_dir / sub_dir / 'lday' / f"sh{symbol}.day"
            if not full_path.exists():
                # 如果 lday 目录下没有，尝试直接在 sh 目录下
                alt_path = self.data_dir / sub_dir / f"{symbol}.day"
                return alt_path
            return full_path
        else:
            # 默认路径
            sz_path = self.data_dir / 'sz' / 'lday' / f"sz{symbol}.day"
            sh_path = self.data_dir / 'sh' / 'lday' / f"sh{symbol}.day"
            if sz_path.exists():
                return sz_path
            elif sh_path.exists():
                return sh_path
            else:
                # 尝试不带市场前缀的路径
                sz_alt_path = self.data_dir / 'sz' / f"{symbol}.day"
                sh_alt_path = self.data_dir / 'sh' / f"{symbol}.day"
                if sz_alt_path.exists():
                    return sz_alt_path
                elif sh_alt_path.exists():
                    return sh_alt_path
                else:
                    # 默认返回深圳路径
                    return self.data_dir / 'sz' / f"{symbol}.day"
    
    def _parse_day_file(self, file_path: Path) -> List[dict]:
        """
        解析通达信日线数据文件
        
        通达信 .day 文件格式 (每条记录32字节):
        - 日期 (int): 4字节，格式 YYYYMMDD
        - 开盘价 (int): 4字节，实际价格需除以100
        - 最高价 (int): 4字节，实际价格需除以100
        - 最低价 (int): 4字节，实际价格需除以100
        - 收盘价 (int): 4字节，实际价格需除以100
        - 成交额 (float): 4字节
        - 成交量 (int): 4字节
        - 其他字段: 4字节 (保留字段)
        
        Args:
            file_path: 文件路径
            
        Returns:
            解析后的数据记录列表
        """
        records = []
        
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
                
            # 每条记录32字节
            record_size = 32
            num_records = len(content) // record_size
            
            for i in range(num_records):
                start_idx = i * record_size
                end_idx = start_idx + record_size
                record_data = content[start_idx:end_idx]
                
                # 解包数据 - 修正格式
                # 格式: I(日期) I(开盘价*100) I(最高价*100) I(最低价*100) I(收盘价*100) f(成交额) I(成交量) I(保留)
                date_int, open_raw, high_raw, low_raw, close_raw, amount, volume, reserved = struct.unpack('<IIIIIfII', record_data)
                
                # 转换日期格式
                date_str = str(date_int)
                if len(date_str) == 8:
                    year = int(date_str[:4])
                    month = int(date_str[4:6])
                    day = int(date_str[6:8])
                    date = datetime(year, month, day)
                else:
                    logger.warning(f"无效的日期格式: {date_int}")
                    continue
                
                # 价格数据需要除以100还原真实价格
                open_price = open_raw / 100.0
                high_price = high_raw / 100.0
                low_price = low_raw / 100.0
                close_price = close_raw / 100.0
                
                # 过滤无效数据（价格为0或负数）
                if open_price <= 0 or high_price <= 0 or low_price <= 0 or close_price <= 0:
                    logger.debug(f"跳过无效数据记录: {date_int}")
                    continue
                
                # 添加记录
                records.append({
                    'Date': date,
                    'Open': round(open_price, 2),
                    'High': round(high_price, 2),
                    'Low': round(low_price, 2),
                    'Close': round(close_price, 2),
                    'Volume': volume,
                    'Amount': round(amount, 2) if amount > 0 else 0
                })
                
        except Exception as e:
            logger.error(f"解析通达信日线文件失败: {e}")
            return []
        
        return records
    
    def _filter_by_period(self, df: pd.DataFrame, period: str) -> pd.DataFrame:
        """
        根据 period 参数过滤数据
        
        Args:
            df: 原始数据 DataFrame
            period: 时间周期参数
            
        Returns:
            过滤后的数据
        """
        if df.empty:
            return df
        
        # 获取最新的日期
        latest_date = df.index.max()
        
        # 周期映射到天数
        period_days = {
            '1d': 1,
            '5d': 5,
            '1mo': 30,
            '3mo': 90,
            '6mo': 180,
            '1y': 365,
            '2y': 730,
            '5y': 1825,
            '10y': 3650,
            'ytd': (latest_date - datetime(latest_date.year, 1, 1)).days,
            'max': float('inf')  # 不限制
        }
        
        days = period_days.get(period, 365)  # 默认一年
        
        if days == float('inf'):
            # 不限制，返回全部
            return df
        
        # 计算开始日期
        start_date = latest_date - pd.Timedelta(days=days)
        
        # 过滤数据
        filtered_df = df[df.index >= start_date]
        
        return filtered_df