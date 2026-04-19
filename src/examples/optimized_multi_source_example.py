"""
多数据源使用示例 - 优化版
演示优化后的多数据源功能
"""

import sys
from pathlib import Path
# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.fetcher import DataFetcher
from data.mock_source import MockDataSource
from data.tongxin_source import TongXinDataSource


def example_optimized_multi_source():
    """演示优化后的多数据源功能"""
    print("=" * 70)
    print("优化后的多数据源使用示例")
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
    
    print(f"\n📋 数据源总数: {len(fetcher.sources)}")
    
    # 添加模拟数据源作为备用
    mock_source = MockDataSource()
    fetcher.add_source(mock_source)
    print(f"   {len(fetcher.sources)}. {type(mock_source).__name__} (测试数据源)")
    
    print(f"\n📋 更新后数据源总数: {len(fetcher.sources)}")
    
    print("\n🔍 尝试获取 A股平安银行 (000001) 数据...")
    print("   (将优先尝试本地通达信数据源)")
    
    # 尝试获取A股数据
    df = fetcher.fetch_stock_data("000001", period="6mo")
    
    if df is not None:
        print(f"✅ 成功获取 {len(df)} 条数据")
        print(f"   数据范围: {df.index[0]} 到 {df.index[-1]}")
        print(f"   开盘价: {df['Open'].iloc[0]:.2f} -> {df['Open'].iloc[-1]:.2f}")
        print(f"   收盘价: {df['Close'].iloc[0]:.2f} -> {df['Close'].iloc[-1]:.2f}")
        
        # 检查是否已缓存
        cache_file = Path("./data/cache/000001_6mo_1d.pkl")
        if cache_file.exists():
            print("   📁 数据已被缓存")
        else:
            print("   📁 数据未被缓存（根据数据源类型决定）")
    else:
        print("❌ 无法获取数据")
    
    print("\n🔍 演示缓存策略:")
    print("   - 通达信数据源: 不缓存")
    print("   - Mock数据源: 不缓存")
    print("   - 其他数据源: 缓存")
    
    # 清空现有源，只保留通达信源
    fetcher.sources.clear()
    fetcher.add_source(TongXinDataSource())
    
    print("\n🔍 尝试获取通达信数据源数据...")
    df = fetcher.fetch_stock_data("000001", period="1mo")
    
    if df is not None:
        print(f"✅ 从通达信成功获取 {len(df)} 条数据")
        # 通达信数据不会被缓存
        print("   📁 通达信数据不会被缓存（按配置）")
    else:
        print("❌ 通达信数据源无数据（可能目录不存在或文件不存在）")


def example_manual_source_with_cache_policy():
    """演示手动添加数据源时的缓存策略"""
    print("\n" + "=" * 70)
    print("缓存策略演示")
    print("=" * 70)
    
    # 创建一个不启用缓存的fetcher
    fetcher = DataFetcher(cache_enabled=True, use_local_data_first=False)
    
    # 清空默认数据源
    fetcher.sources.clear()
    
    # 添加通达信数据源
    try:
        tongxin_source = TongXinDataSource(data_dir='D:/new_tdx64/vipdoc/')
        fetcher.add_source(tongxin_source)
        print("✅ 已添加通达信数据源")
    except Exception as e:
        print(f"⚠️  无法添加通达信数据源: {e}")
        # 添加模拟数据源作为后备
        fetcher.add_source(MockDataSource())
        print("✅ 已添加模拟数据源作为后备")
    
    # 添加模拟数据源
    fetcher.add_source(MockDataSource())
    print("✅ 已添加模拟数据源")
    
    print(f"\n📊 当前数据源数量: {len(fetcher.sources)}")
    
    # 测试数据获取
    print("\n🔍 尝试获取 A股数据...")
    df = fetcher.fetch_stock_data("000001", period="1mo")
    
    if df is not None:
        print(f"✅ 成功获取 {len(df)} 条数据")
        print("   (根据缓存策略，此数据不会被缓存)")
    else:
        print("❌ 数据源无法获取数据")


if __name__ == "__main__":
    example_optimized_multi_source()
    example_manual_source_with_cache_policy()
    print("\n✨ 示例完成!")