"""
多数据源使用示例
演示如何使用不同的数据源获取数据，特别针对A股市场
"""

import sys
from pathlib import Path
# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.fetcher import DataFetcher
from data.mock_source import MockDataSource
from data.tongxin_source import TongXinDataSource


def example_multi_source():
    """演示多数据源的使用"""
    print("=" * 70)
    print("多数据源使用示例 - A股数据获取")
    print("=" * 70)
    
    # 创建数据获取器（优先使用本地数据源）
    fetcher = DataFetcher(
        cache_enabled=True,
        max_retries=3,
        retry_delay=2.0,
        use_local_data_first=True
    )
    
    print("\n📊 当前可用数据源 (按优先级排序):")
    for i, source in enumerate(fetcher.sources, 1):
        source_name = type(source).__name__
        source_type = "本地数据源" if "TongXin" in source_name else "远程数据源"
        print(f"   {i}. {source_name} ({source_type})")
    
    # 添加模拟数据源作为备用
    mock_source = MockDataSource()
    fetcher.add_source(mock_source)
    print(f"   {len(fetcher.sources)}. {type(mock_source).__name__} (测试数据源)")
    
    print("\n🔍 尝试获取 A股平安银行 (000001) 数据...")
    print("   (将优先尝试本地通达信数据源，然后是远程数据源)")
    
    # 尝试获取A股数据
    df = fetcher.fetch_stock_data("000001", period="6mo")
    
    if df is not None:
        print(f"✅ 成功获取 {len(df)} 条数据")
        print(f"   数据范围: {df.index[0]} 到 {df.index[-1]}")
        print(f"   开盘价: {df['Open'].iloc[0]:.2f} -> {df['Open'].iloc[-1]:.2f}")
        print(f"   收盘价: {df['Close'].iloc[0]:.2f} -> {df['Close'].iloc[-1]:.2f}")
    else:
        print("❌ 所有数据源都无法获取数据")
        print("   (如果通达信数据源未配置，会尝试远程数据源)")
    
    print("\n🔍 尝试获取 AAPL 数据 (非A股)...")
    df = fetcher.fetch_stock_data("AAPL", period="1mo")
    
    if df is not None:
        print(f"✅ 从远程数据源成功获取 {len(df)} 条数据")
        print(f"   数据范围: {df.index[0]} 到 {df.index[-1]}")
    else:
        print("❌ 远程数据源也无法获取数据 (可能是API限流)")
    
    print("\n🔍 添加模拟数据源作为更高优先级...")
    # 插入到最前面，具有最高优先级
    fetcher.sources.insert(0, MockDataSource())
    
    print("\n🔍 再次尝试获取数据 (现在会优先使用模拟数据源)...")
    df = fetcher.fetch_stock_data("AAPL", period="1mo")
    
    if df is not None:
        print(f"✅ 从模拟数据源成功获取 {len(df)} 条数据")
        print(f"   数据范围: {df.index[0]} 到 {df.index[-1]}")
        print("\n   数据预览:")
        print(df.head())


def example_manual_source_selection():
    """演示如何手动选择数据源"""
    print("\n" + "=" * 70)
    print("手动数据源选择示例")
    print("=" * 70)
    
    # 创建一个只包含通达信数据源的获取器
    fetcher = DataFetcher(cache_enabled=False, use_local_data_first=False)
    
    # 清空默认数据源
    fetcher.sources.clear()
    
    # 添加通达信数据源
    try:
        tongxin_source = TongXinDataSource(data_dir='./data/tongxin')
        fetcher.add_source(tongxin_source)
    except Exception as e:
        print(f"⚠️  无法添加通达信数据源: {e}")
        # 如果无法添加，我们使用模拟数据源代替
        fetcher.add_source(MockDataSource())
    
    # 添加模拟数据源作为后备
    fetcher.add_source(MockDataSource())
    
    print("\n📊 当前数据源:")
    for i, source in enumerate(fetcher.sources, 1):
        print(f"   {i}. {type(source).__name__}")
    
    print("\n🔍 尝试获取 A股数据...")
    df = fetcher.fetch_stock_data("000001", period="3mo")
    
    if df is not None:
        print(f"✅ 成功获取 {len(df)} 条数据")
        if 'Amount' in df.columns:
            print("   (包含成交金额字段，可能来自通达信数据源)")
    else:
        print("❌ 数据源无法获取数据")


if __name__ == "__main__":
    example_multi_source()
    example_manual_source_selection()
    print("\n✨ 示例完成!")