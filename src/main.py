"""
Lianghua Code - 量化交易框架主程序

这是一个示例程序，展示如何使用数据获取和策略模块。
"""

from data.fetcher import DataFetcher
from strategy.examples.moving_average import MovingAverageStrategy
from utils.logger import get_logger

logger = get_logger(__name__)


def main():
    """主函数 - 演示数据获取和策略信号生成"""
    
    print("=" * 60)
    print("🚀 Lianghua Code - 量化交易框架")
    print("=" * 60)
    
    # 1. 获取数据
    print("\n📊 步骤 1: 获取股票数据...")
    fetcher = DataFetcher()
    df = fetcher.fetch_stock_data("000001", period="6mo", interval="1d")
    
    if df is None:
        logger.error("无法获取数据，程序退出")
        return
    
    print(f"✅ 成功获取 {len(df)} 条数据")
    print(f"\n数据概览:")
    print(df[["Open", "High", "Low", "Close", "Volume"]].tail())
    
    # 2. 初始化策略
    print("\n🎯 步骤 2: 初始化交易策略...")
    strategy = MovingAverageStrategy(short_window=30, long_window=60)
    strategy.initialize()
    
    # 3. 运行策略（模拟）
    print("\n🔄 步骤 3: 运行策略分析...")
    signal = strategy.on_data(df)
    
    print(f"\n📋 最新交易信号:")
    print(f"   动作: {signal['action']}")
    print(f"   数量: {signal['quantity']}")
    
    # 4. 显示统计信息
    print("\n📈 数据统计:")
    print(f"   最新收盘价: ${df['Close'].iloc[-1]:.2f}")
    print(f"   最高价: ${df['High'].max():.2f}")
    print(f"   最低价: ${df['Low'].min():.2f}")
    print(f"   平均成交量: {df['Volume'].mean():.0f}")
    
    print("\n" + "=" * 60)
    print("✨ 演示完成！")
    print("=" * 60)
    print("\n下一步:")
    print("  • 查看 QUICKSTART.md 学习更多功能")
    print("  • 创建你自己的策略")
    print("  • 实现回测引擎")


if __name__ == "__main__":
    main()
