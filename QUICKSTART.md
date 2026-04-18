# 快速开始指南

## 🚀 5分钟上手

### 1. 环境设置

```bash
# 克隆项目
cd lianghuacode

# 安装 uv（如果还没有安装）
pip install uv

# 创建虚拟环境并安装依赖
uv venv
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate     # Windows

# 安装项目依赖
uv pip install -e .
```

### 2. 运行第一个程序

```bash
# 运行主程序
uv run python src/main.py
```

---

## 📚 核心概念

### 数据获取

```python
from src.data.fetcher import DataFetcher

# 创建数据获取器
fetcher = DataFetcher()

# 获取 Apple 股票数据
df = fetcher.fetch_stock_data('AAPL', period='6mo')
print(df.head())
print(df.tail())
```

### 创建策略

```python
from src.strategy.base import BaseStrategy
import pandas as pd

class MyStrategy(BaseStrategy):
    def __init__(self):
        super().__init__(name="MyFirstStrategy")
    
    def initialize(self):
        print("策略初始化")
    
    def on_data(self, data: pd.DataFrame):
        # 在这里实现你的交易逻辑
        return {'action': 'hold', 'quantity': 0}
    
    def on_trade(self, trade):
        print(f"成交: {trade}")

# 使用策略
strategy = MyStrategy()
strategy.initialize()
```

### 运行回测（待实现）

```python
from src.backtest.engine import BacktestEngine
from src.strategy.examples.moving_average import MovingAverageStrategy

# 创建回测引擎
engine = BacktestEngine(
    strategy=MovingAverageStrategy(short_window=20, long_window=50),
    symbol='AAPL',
    start_date='2023-01-01',
    end_date='2024-01-01'
)

# 运行回测
results = engine.run()
print(results.summary())
```

---

## 🛠️ 常用命令

```bash
# 运行测试
pytest tests/ -v

# 运行测试并生成覆盖率报告
pytest tests/ --cov=src --cov-report=html

# 代码格式化
black src/ tests/

# 代码检查
flake8 src/ tests/

# 类型检查
mypy src/

# 清理缓存
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

---

## 📖 学习路径

### Level 1: 初学者
1. ✅ 理解项目结构
2. ✅ 运行示例代码
3. ✅ 修改现有策略参数
4. ✅ 获取不同股票的数据

### Level 2: 进阶者
1. 📝 创建自己的策略
2. 📝 实现技术指标计算
3. 📝 自定义回测参数
4. 📝 分析回测结果

### Level 3: 专家
1. 🔥 优化策略性能
2. 🔥 实现多策略组合
3. 🔥 添加风险管理
4. 🔥 连接实盘交易接口

---

## 💡 最佳实践

### 1. 策略开发
- 从简单的策略开始（如移动平均线）
- 先在历史数据上回测
- 逐步增加复杂度
- 始终记录交易日志

### 2. 数据处理
- 使用缓存避免重复下载
- 验证数据质量（缺失值、异常值）
- 合理选择时间周期和间隔
- 注意时区和交易日历

### 3. 风险控制
- 设置止损止盈
- 控制单笔交易仓位
- 分散投资（多只股票）
- 定期评估策略表现

### 4. 代码组织
- 每个策略一个文件
- 使用配置管理参数
- 编写清晰的注释
- 保持函数小而专注

---

## ❓ 常见问题

### Q: 如何添加新的数据源？
A: 在 `src/data/` 目录下创建新的 fetcher 类，继承基类并实现数据获取方法。

### Q: 回测结果不准确怎么办？
A: 检查以下几点：
- 数据是否完整
- 是否考虑了滑点和手续费
- 是否正确处理了除权除息
- 是否有未来函数（look-ahead bias）

### Q: 如何提高策略性能？
A: 
- 优化参数（使用网格搜索或遗传算法）
- 添加更多技术指标
- 结合多个信号
- 考虑市场状态（牛市/熊市）

### Q: 如何调试策略？
A:
- 使用日志记录关键信息
- 打印中间计算结果
- 可视化交易信号
- 单步调试回测过程

---

## 📞 获取帮助

- 📖 查看 [README.md](README.md) 了解项目概况
- 📋 查看 [OPTIMIZATION_PLAN.md](OPTIMIZATION_PLAN.md) 了解优化方向
- 🐛 遇到问题请提交 Issue
- 💬 参与讨论和改进

---

## 🎉 下一步

现在你已经了解了基础知识，可以：

1. **探索示例代码** - 查看 `src/strategy/examples/` 中的策略实现
2. **创建你的第一个策略** - 基于模板开发自己的交易策略
3. **运行回测** - 在历史数据上测试策略表现
4. **贡献代码** - 欢迎提交 PR 改进项目

祝你量化交易之旅愉快！📈
