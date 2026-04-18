"""
多数据源使用示例
演示如何使用不同的数据源获取数据
"""

from src.data.fetcher import DataFetcher
from src.data.mock_source import MockDataSource


def example_multi_source():
    """演示多数据源的使用"""
    print("=" * 60)
    print("多数据源使用示例")
    print("=" * 60)
    
    # 创建数据获取器
    fetcher = DataFetcher(
        cache_enabled=True,
        max_retries=3,
        retry_delay=2.0
    )
    
    print("\n📊 当前可用数据源:")
    for i, source in enumerate(fetcher.sources, 1):
        print(f"   {i}. {type(source).__name__}")
    
    # 添加模拟数据源作为备用
    mock_source = MockDataSource()
    fetcher.add_source(mock_source)
    print(f"   {len(fetcher.sources)}. {type(mock_source).__name__} (备用)")
    
    print("\n🔍 尝试获取 AAPL 数据...")
    print("   (将依次尝试各个数据源)")
    
    # 尝试获取数据（由于API限流，会尝试所有数据源）
    df = fetcher.fetch_stock_data("AAPL", period="1mo")
    
    if df is not None:
        print(f"✅ 成功获取 {len(df)} 条数据")
        print(f"   数据范围: {df.index[0]} 到 {df.index[-1]}")
        print(f"   开盘价: {df['Open'].iloc[0]:.2f} -> {df['Open'].iloc[-1]:.2f}")
    else:
        print("❌ 所有数据源都无法获取数据")
        print("   (这可能是由于API限流，但我们的多数据源架构已准备就绪)")
    
    print("\n🔍 尝试使用模拟数据源获取数据...")
    # 清空其他数据源，只使用模拟源
    fetcher.sources.clear()
    fetcher.add_source(mock_source)
    
    df = fetcher.fetch_stock_data("AAPL", period="1mo")
    
    if df is not None:
        print(f"✅ 从模拟数据源成功获取 {len(df)} 条数据")
        print(f"   数据范围: {df.index[0]} 到 {df.index[-1]}")
        print(f"   开盘价: {df['Open'].iloc[0]:.2f} -> {df['Open'].iloc[-1]:.2f}")
        print("\n   数据预览:")
        print(df.head())
    else:
        print("❌ 模拟数据源也无法获取数据")


if __name__ == "__main__":
    example_multi_source()
    print("\n✨ 示例完成!")
