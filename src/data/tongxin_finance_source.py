"""
通达信财务数据源实现
支持从本地通达信财务数据文件获取A股财务数据
"""
import struct
import pandas as pd
from typing import Optional, List, Dict
from pathlib import Path
from datetime import datetime
import os
from .fetcher import DataSource
from utils.logger import get_logger

logger = get_logger(__name__)


class TongXinFinanceSource:
    """
    通达信财务数据源实现
    从本地通达信财务数据文件获取A股财务数据
    """
    
    def __init__(self, data_dir: Optional[str] = None):
        """
        初始化通达信财务数据源
        
        Args:
            data_dir: 通达信财务数据目录路径，如果为None则尝试从环境变量获取
        """
        # 默认通达信财务数据目录
        default_path = Path("/mnt/d/new_tdx64/vipdoc/cw")
        self.data_dir = Path(data_dir or os.getenv('TONGXIN_FINANCE_DIR', default_path))
        
        if not self.data_dir.exists():
            logger.warning(f"通达信财务数据目录不存在: {self.data_dir}")
    
    def fetch_finance_data(
        self,
        symbol: str
    ) -> Optional[Dict]:
        """
        从通达信财务数据文件获取股票财务数据
        
        Args:
            symbol: 股票代码 (例如: '000001' 或 '000001.SZ')
            
        Returns:
            财务数据字典 或 None
        """
        try:
            # 标准化股票代码格式
            standardized_symbol = self._standardize_symbol(symbol)
            if not standardized_symbol:
                logger.error(f"无效的股票代码格式: {symbol}")
                return None
            
            # 生成通达信财务数据文件路径
            file_path = self._get_finance_file_path(standardized_symbol)
            if not file_path.exists():
                logger.warning(f"通达信财务数据文件不存在: {file_path}")
                return None
            
            logger.info(f"正在读取通达信财务数据文件: {file_path}")
            
            # 解析财务数据文件
            finance_data = self._parse_finance_file(file_path, standardized_symbol)
            
            if not finance_data:
                logger.warning(f"未从文件中解析到财务数据: {file_path}")
                return None
            
            logger.info(f"成功解析通达信财务数据: {standardized_symbol}")
            return finance_data
            
        except Exception as e:
            logger.error(f"从通达信获取 {symbol} 财务数据失败: {e}")
            return None

    def get_financial_indicators(
        self,
        symbol: str
    ) -> Optional[pd.DataFrame]:
        """
        获取股票的财务指标数据
        
        Args:
            symbol: 股票代码
            
        Returns:
            包含财务指标的DataFrame
        """
        finance_data = self.fetch_finance_data(symbol)
        
        if not finance_data:
            return None
        
        # 将财务数据转换为DataFrame格式
        df = pd.DataFrame([finance_data])
        df.set_index('symbol', inplace=True)
        
        return df

    def _standardize_symbol(self, symbol: str) -> Optional[str]:
        """
        标准化股票代码格式
        
        Args:
            symbol: 输入的股票代码 (如 '000001.SZ', '600000.SH', '000001')
            
        Returns:
            标准化的纯数字代码，如果无效则返回 None
        """
        # 移除可能的后缀
        if '.' in symbol:
            code = symbol.split('.')[0]
        else:
            code = symbol
        
        # 如果代码不是6位数字，尝试补零
        if len(code) < 6 and code.isdigit():
            code = code.zfill(6)
        
        # 验证是否为纯数字
        if not code.isdigit():
            return None
        
        # 验证长度
        if len(code) != 6:
            return None
        
        return code
    
    def _get_finance_file_path(self, symbol: str) -> Path:
        """
        获取对应股票的财务数据文件路径
        
        Args:
            symbol: 标准化的6位股票代码
            
        Returns:
            数据文件路径
        """
        # 根据股票代码确定市场
        if symbol.startswith(('00', '30', '15', '16', '18', '12')):
            # 深圳市场
            file_name = f"gp{symbol}.dat"
            return self.data_dir / file_name
        elif symbol.startswith(('60', '68', '51')):
            # 上海市场
            file_name = f"gph{symbol}.dat"
            return self.data_dir / file_name
        else:
            # 默认尝试深圳格式
            file_name = f"gp{symbol}.dat"
            return self.data_dir / file_name
    
    def _parse_finance_file(self, file_path: Path, symbol: str) -> Optional[Dict]:
        """
        解析通达信财务数据文件
        
        根据搜索结果，通达信财务数据结构大概如下：
        typedef struct tdx_basedata_t {
            char m_szMarket; // 市场 '0' 深圳 '1' 上海
            char m_szCode[6];  // 股票代码
            char m_szDate_modified[8]; // 更新日期
            char m_szShare_count_total[14]; // 总股本 10000
            char m_szShare_count_national[14]; // 国家股 10000
            char m_szShare_count_orig[14]; // 发起股 10000
            char m_szShare_count_corp[14]; // 法人股 10000
            char m_szShare_count_b[14]; // B股 10000
            char m_szShare_count_h[14]; // H股 10000
            char m_szShare_count_currency[14]; // 流通股 10000
            char m_szShare_count_employ[14]; // 职工股 10000
            char m_szAsset[14]; // 总资产 1000
            char m_szAsset_currency[14]; // 流动资产 1000
            char m_szAsset_capital[14]; // 固定资产 1000
            char m_szAsset_imma[14]; // 无形资产 1000
            char m_szInvest_long[14]; // 长期投资 1000
            char m_szDebt_currency[14]; // 流动负债 1000
            char m_szDebit_long[14]; // 长期负债 1000
            char m_szAcc_fund[14]; // 公积金 1000
            char m_szNet_asset[14]; // 净资产 1000
            char m_szMain_income[14]; // 主营收入 1000
            char m_szMain_profit[14]; // 主营利益 1000
            char m_szOther_profit[14]; // 其他利益 1000
            char m_szBusiness_profit[14]; // 营业利益 1000
            char m_szInvest_profit[14]; // 投资收益 1000
            char m_szAllow_profit[14]; // 补贴收入 1000
            char m_szOut_profit[14]; // 业外收支 1000
            char m_szProfit_regulate[14]; // 损益调整 1000
            char m_szTotal_profit[14]; // 利润总额 1000
            char m_szProfit_aftertax[14]; // 税后利益 1000
            char m_szNet_profit[14]; // 净利益 1000
            char m_szProfit_ud[14]; // 未分利润 1000
            char m_szNet_asset_ps_regulate[14]; // 每股净资2
            char m_szDate_begin[8]; // 上市日期
        }TDX_BASEDATA, *PTDX_BASEDATA;
        """
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
                
            # 财务数据结构体大小约为0x521字节
            record_size = 0x521  # 1313字节
            if len(content) < record_size:
                logger.warning(f"财务数据文件太小，无法解析: {file_path}")
                return None
            
            # 解析财务数据
            # 由于实际格式可能与搜索结果略有差异，我们先尝试解析关键字段
            try:
                # 解析前部分数据结构
                offset = 0
                
                # 市场标识 (1字节)
                market = struct.unpack_from('c', content, offset)[0]
                offset += 1
                
                # 股票代码 (6字节)
                code_bytes = struct.unpack_from('6s', content, offset)[0]
                code = code_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                offset += 6
                
                # 更新日期 (8字节)
                date_modified_bytes = struct.unpack_from('8s', content, offset)[0]
                date_modified = date_modified_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                offset += 8
                
                # 解析财务数据字段（以万为单位的数据，需要除以10000转换为实际值）
                # 总股本 (14字节字符串)
                share_count_total_bytes = struct.unpack_from('14s', content, offset)[0]
                share_count_total_str = share_count_total_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                share_count_total = self._parse_float_field(share_count_total_str, divisor=10000)
                offset += 14
                
                # 国家股 (14字节字符串)
                share_count_national_bytes = struct.unpack_from('14s', content, offset)[0]
                share_count_national_str = share_count_national_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                share_count_national = self._parse_float_field(share_count_national_str, divisor=10000)
                offset += 14
                
                # 发起股 (14字节字符串)
                share_count_orig_bytes = struct.unpack_from('14s', content, offset)[0]
                share_count_orig_str = share_count_orig_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                share_count_orig = self._parse_float_field(share_count_orig_str, divisor=10000)
                offset += 14
                
                # 法人股 (14字节字符串)
                share_count_corp_bytes = struct.unpack_from('14s', content, offset)[0]
                share_count_corp_str = share_count_corp_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                share_count_corp = self._parse_float_field(share_count_corp_str, divisor=10000)
                offset += 14
                
                # B股 (14字节字符串)
                share_count_b_bytes = struct.unpack_from('14s', content, offset)[0]
                share_count_b_str = share_count_b_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                share_count_b = self._parse_float_field(share_count_b_str, divisor=10000)
                offset += 14
                
                # H股 (14字节字符串)
                share_count_h_bytes = struct.unpack_from('14s', content, offset)[0]
                share_count_h_str = share_count_h_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                share_count_h = self._parse_float_field(share_count_h_str, divisor=10000)
                offset += 14
                
                # 流通股 (14字节字符串)
                share_count_currency_bytes = struct.unpack_from('14s', content, offset)[0]
                share_count_currency_str = share_count_currency_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                share_count_currency = self._parse_float_field(share_count_currency_str, divisor=10000)
                offset += 14
                
                # 职工股 (14字节字符串)
                share_count_employ_bytes = struct.unpack_from('14s', content, offset)[0]
                share_count_employ_str = share_count_employ_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                share_count_employ = self._parse_float_field(share_count_employ_str, divisor=10000)
                offset += 14
                
                # 跳过一些未知字段
                offset += 14  # m_szUnkown1
                
                # 总资产 (14字节字符串，以千元为单位，需要除以1000转换为实际值)
                asset_bytes = struct.unpack_from('14s', content, offset)[0]
                asset_str = asset_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                asset = self._parse_float_field(asset_str, divisor=1000)
                offset += 14
                
                # 流动资产 (14字节字符串)
                asset_currency_bytes = struct.unpack_from('14s', content, offset)[0]
                asset_currency_str = asset_currency_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                asset_currency = self._parse_float_field(asset_currency_str, divisor=1000)
                offset += 14
                
                # 固定资产 (14字节字符串)
                asset_capital_bytes = struct.unpack_from('14s', content, offset)[0]
                asset_capital_str = asset_capital_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                asset_capital = self._parse_float_field(asset_capital_str, divisor=1000)
                offset += 14
                
                # 无形资产 (14字节字符串)
                asset_imma_bytes = struct.unpack_from('14s', content, offset)[0]
                asset_imma_str = asset_imma_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                asset_imma = self._parse_float_field(asset_imma_str, divisor=1000)
                offset += 14
                
                # 长期投资 (14字节字符串)
                invest_long_bytes = struct.unpack_from('14s', content, offset)[0]
                invest_long_str = invest_long_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                invest_long = self._parse_float_field(invest_long_str, divisor=1000)
                offset += 14
                
                # 流动负债 (14字节字符串)
                debt_currency_bytes = struct.unpack_from('14s', content, offset)[0]
                debt_currency_str = debt_currency_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                debt_currency = self._parse_float_field(debt_currency_str, divisor=1000)
                offset += 14
                
                # 长期负债 (14字节字符串)
                debt_long_bytes = struct.unpack_from('14s', content, offset)[0]
                debt_long_str = debt_long_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                debt_long = self._parse_float_field(debt_long_str, divisor=1000)
                offset += 14
                
                # 公积金 (14字节字符串)
                acc_fund_bytes = struct.unpack_from('14s', content, offset)[0]
                acc_fund_str = acc_fund_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                acc_fund = self._parse_float_field(acc_fund_str, divisor=1000)
                offset += 14
                
                # 净资产 (14字节字符串)
                net_asset_bytes = struct.unpack_from('14s', content, offset)[0]
                net_asset_str = net_asset_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                net_asset = self._parse_float_field(net_asset_str, divisor=1000)
                offset += 14
                
                # 主营收入 (14字节字符串)
                main_income_bytes = struct.unpack_from('14s', content, offset)[0]
                main_income_str = main_income_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                main_income = self._parse_float_field(main_income_str, divisor=1000)
                offset += 14
                
                # 主营利润 (14字节字符串)
                main_profit_bytes = struct.unpack_from('14s', content, offset)[0]
                main_profit_str = main_profit_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                main_profit = self._parse_float_field(main_profit_str, divisor=1000)
                offset += 14
                
                # 其他利润 (14字节字符串)
                other_profit_bytes = struct.unpack_from('14s', content, offset)[0]
                other_profit_str = other_profit_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                other_profit = self._parse_float_field(other_profit_str, divisor=1000)
                offset += 14
                
                # 营业利润 (14字节字符串)
                business_profit_bytes = struct.unpack_from('14s', content, offset)[0]
                business_profit_str = business_profit_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                business_profit = self._parse_float_field(business_profit_str, divisor=1000)
                offset += 14
                
                # 投资收益 (14字节字符串)
                invest_profit_bytes = struct.unpack_from('14s', content, offset)[0]
                invest_profit_str = invest_profit_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                invest_profit = self._parse_float_field(invest_profit_str, divisor=1000)
                offset += 14
                
                # 补贴收入 (14字节字符串)
                allow_profit_bytes = struct.unpack_from('14s', content, offset)[0]
                allow_profit_str = allow_profit_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                allow_profit = self._parse_float_field(allow_profit_str, divisor=1000)
                offset += 14
                
                # 业外收支 (14字节字符串)
                out_profit_bytes = struct.unpack_from('14s', content, offset)[0]
                out_profit_str = out_profit_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                out_profit = self._parse_float_field(out_profit_str, divisor=1000)
                offset += 14
                
                # 损益调整 (14字节字符串)
                profit_regulate_bytes = struct.unpack_from('14s', content, offset)[0]
                profit_regulate_str = profit_regulate_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                profit_regulate = self._parse_float_field(profit_regulate_str, divisor=1000)
                offset += 14
                
                # 利润总额 (14字节字符串)
                total_profit_bytes = struct.unpack_from('14s', content, offset)[0]
                total_profit_str = total_profit_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                total_profit = self._parse_float_field(total_profit_str, divisor=1000)
                offset += 14
                
                # 税后利润 (14字节字符串)
                profit_aftertax_bytes = struct.unpack_from('14s', content, offset)[0]
                profit_aftertax_str = profit_aftertax_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                profit_aftertax = self._parse_float_field(profit_aftertax_str, divisor=1000)
                offset += 14
                
                # 净利润 (14字节字符串)
                net_profit_bytes = struct.unpack_from('14s', content, offset)[0]
                net_profit_str = net_profit_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                net_profit = self._parse_float_field(net_profit_str, divisor=1000)
                offset += 14
                
                # 未分配利润 (14字节字符串)
                profit_ud_bytes = struct.unpack_from('14s', content, offset)[0]
                profit_ud_str = profit_ud_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                profit_ud = self._parse_float_field(profit_ud_str, divisor=1000)
                offset += 14
                
                # 每股净资产 (14字节字符串)
                net_asset_ps_bytes = struct.unpack_from('14s', content, offset)[0]
                net_asset_ps_str = net_asset_ps_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                net_asset_ps = self._parse_float_field(net_asset_ps_str, divisor=100)
                offset += 14
                
                # 跳过一些未知字段
                offset += 3  # m_szUnknown2
                offset += 4  # m_szUnknown3
                offset += 2  # m_szUnknown4
                
                # 上市日期 (8字节)
                date_begin_bytes = struct.unpack_from('8s', content, offset)[0]
                date_begin = date_begin_bytes.decode('utf-8', errors='ignore').strip('\x00 ')
                
                # 构造返回的财务数据字典
                finance_dict = {
                    'symbol': symbol,
                    'market': market.decode('utf-8', errors='ignore'),
                    'code': code,
                    'updated_date': date_modified,
                    'total_share_capital': share_count_total,
                    'national_share': share_count_national,
                    'initiator_share': share_count_orig,
                    'corporate_share': share_count_corp,
                    'b_share': share_count_b,
                    'h_share': share_count_h,
                    'circulating_share': share_count_currency,
                    'employee_share': share_count_employ,
                    'total_assets': asset,
                    'current_assets': asset_currency,
                    'fixed_assets': asset_capital,
                    'intangible_assets': asset_imma,
                    'long_term_investment': invest_long,
                    'current_liabilities': debt_currency,
                    'long_term_liabilities': debt_long,
                    'reserve_fund': acc_fund,
                    'net_assets': net_asset,
                    'main_business_income': main_income,
                    'main_business_profit': main_profit,
                    'other_profit': other_profit,
                    'operating_profit': business_profit,
                    'investment_income': invest_profit,
                    'subsidy_income': allow_profit,
                    'non_operating_income_expense': out_profit,
                    'profit_adjustment': profit_regulate,
                    'total_profit': total_profit,
                    'after_tax_profit': profit_aftertax,
                    'net_profit': net_profit,
                    'undistributed_profit': profit_ud,
                    'net_asset_per_share': net_asset_ps,
                    'listing_date': date_begin
                }
                
                return finance_dict
                
            except struct.error as e:
                logger.error(f"解析财务数据结构失败: {e}")
                return None
                
        except Exception as e:
            logger.error(f"解析通达信财务数据文件失败: {e}")
            return None

    def _parse_float_field(self, field_str: str, divisor: float = 1.0) -> float:
        """
        Parse financial data field string to float
        
        Args:
            field_str: Field string
            divisor: divisor for unit conversion
            
        Returns:
            Parsed float value
        """
        if not field_str or field_str.isspace():
            return 0.0
        
        try:
            # Remove possible non-digit characters
            clean_str = ''.join(c for c in field_str if c.isdigit() or c in '.-+')
            if not clean_str:
                return 0.0
            
            value = float(clean_str)
            return value / divisor
        except ValueError:
            logger.debug(f"Unable to parse financial data field: {field_str}")
            return 0.0