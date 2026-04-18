# 项目优化建议与实施计划

## 📊 项目现状分析

### 当前状态
- ✅ 项目脚手架已建立
- ✅ 基础依赖列表已定义（requirements.txt）
- ✅ VS Code 任务配置完成
- ❌ 依赖管理不统一
- ❌ 代码结构混乱
- ❌ 缺少核心功能模块
- ❌ 无测试框架
- ❌ 无配置管理
- ❌ 无日志系统

---

## 🔧 立即需要优化的问题

### 1. 统一依赖管理 ⚡ 高优先级

**当前问题：**
```toml
# pyproject.toml - dependencies 为空
dependencies = []

# requirements.txt - 有内容但无版本锁定
pandas
numpy
matplotlib
scipy
yfinance
```

**建议方案：**
更新 `pyproject.toml`，将所有依赖迁移过去并添加版本号：

```toml
[project]
name = "lianghuacode"
version = "0.1.0"
description = "A Python framework for quantitative trading"
readme = "README.md"
requires-python = ">=3.13"
dependencies = [
    "pandas>=2.0.0,<3.0.0",
    "numpy>=1.24.0,<2.0.0",
    "matplotlib>=3.7.0,<4.0.0",
    "scipy>=1.10.0,<2.0.0",
    "yfinance>=0.2.0,<1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-cov>=4.1.0",
    "black>=23.0.0",
    "flake8>=6.0.0",
    "mypy>=1.5.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

**执行步骤：**
1. 更新 pyproject.toml
2. 运行 `uv sync` 同步依赖
3. 标记 requirements.txt 为弃用或删除

---

### 2. 清理重复代码 ⚡ 高优先级

**当前问题：**
- `/main.py` 和 `/src/main.py` 功能重复

**建议方案：**
保留 `src/main.py` 作为唯一入口点，根目录 `main.py` 改为：

```python
"""
兼容层 - 从 src.main 导入
此文件仅为向后兼容，建议使用 src.main
"""
from src.main import main

if __name__ == "__main__":
    main()
```

或者直接删除根目录的 `main.py`。

---

### 3. 创建模块化目录结构 ⚡ 高优先级

**建议的目录结构：**

```bash
# 创建核心模块目录
mkdir -p src/{config,data,strategy,backtest,execution,analysis,utils}
mkdir -p tests
mkdir -p configs
mkdir -p docs
mkdir -p notebooks

# 创建 __init__.py 文件使目录成为 Python 包
touch src/__init__.py
touch src/config/__init__.py
touch src/data/__init__.py
touch src/strategy/__init__.py
touch src/backtest/__init__.py
touch src/execution/__init__.py
touch src/analysis/__init__.py
touch src/utils/__init__.py
touch tests/__init__.py
```

---

### 4. 实现配置管理系统 🔶 中优先级

**创建配置文件：**

```yaml
# configs/default.yaml
app:
  name: "Lianghua Code"
  version: "0.1.0"
  
data:
  source: "yahoo"
  cache_enabled: true
  cache_dir: "./data/cache"
  default_period: "1y"
  default_interval: "1d"
  
trading:
  initial_capital: 100000
  commission_rate: 0.001
  slippage: 0.001
  max_position_size: 0.1
  
logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: "./logs/trading.log"
  max_bytes: 10485760  # 10MB
  backup_count: 5
  
backtest:
  start_date: "2020-01-01"
  end_date: "2024-01-01"
  benchmark: "^GSPC"  # S&P 500
```

**创建配置管理器：**

```python
# src/config/settings.py
import yaml
from pathlib import Path
from typing import Dict, Any

class Settings:
    """配置管理器"""
    
    def __init__(self, config_path: str = "configs/default.yaml"):
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self.load()
    
    def load(self):
        """加载配置文件"""
        if self.config_path.exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)
        else:
            self._config = self._get_default_config()
    
    def get(self, key: str, default=None):
        """获取配置值"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        return value
    
    def _get_default_config(self) -> Dict[str, Any]:
        """返回默认配置"""
        return {
            'app': {'name': 'Lianghua Code', 'version': '0.1.0'},
            'data': {'source': 'yahoo', 'cache_enabled': True},
            'trading': {'initial_capital': 100000},
            'logging': {'level': 'INFO'},
        }

# 全局配置实例
settings = Settings()
```

---

### 5. 实现日志系统 🔶 中优先级

**创建日志工具：**

```python
# src/utils/logger.py
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from ..config.settings import settings

def setup_logger(name: str = None) -> logging.Logger:
    """设置日志记录器"""
    logger = logging.getLogger(name or 'lianghuacode')
    
    # 避免重复添加 handler
    if logger.handlers:
        return logger
    
    logger.setLevel(getattr(logging, settings.get('logging.level', 'INFO')))
    
    # 格式化器
    formatter = logging.Formatter(
        settings.get('logging.format', 
                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    )
    
    # 控制台 handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件 handler
    log_file = Path(settings.get('logging.file', './logs/trading.log'))
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=settings.get('logging.max_bytes', 10485760),
        backupCount=settings.get('logging.backup_count', 5)
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger

# 便捷函数
def get_logger(name: str = None) -> logging.Logger:
    """获取日志记录器"""
    return setup_logger(name)
```

---

### 6. 创建数据获取模块 🔶 中优先级

**示例实现：**

```python
# src/data/fetcher.py
import yfinance as yf
import pandas as pd
from typing import Optional
from ..utils.logger import get_logger

logger = get_logger(__name__)

class DataFetcher:
    """数据获取器"""
    
    def __init__(self, source: str = 'yahoo'):
        self.source = source
        logger.info(f"初始化数据获取器，来源: {source}")
    
    def fetch_stock_data(
        self,
        symbol: str,
        period: str = '1y',
        interval: str = '1d'
    ) -> Optional[pd.DataFrame]:
        """
        获取股票数据
        
        Args:
            symbol: 股票代码
            period: 时间周期 (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: 时间间隔 (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        
        Returns:
            DataFrame 包含 OHLCV 数据
        """
        try:
            logger.info(f"获取 {symbol} 的数据，周期: {period}")
            stock = yf.Ticker(symbol)
            df = stock.history(period=period, interval=interval)
            
            if df.empty:
                logger.warning(f"{symbol} 没有获取到数据")
                return None
            
            logger.info(f"成功获取 {len(df)} 条数据")
            return df
        
        except Exception as e:
            logger.error(f"获取数据失败: {e}")
            return None
    
    def fetch_multiple_stocks(
        self,
        symbols: list,
        period: str = '1y',
        interval: str = '1d'
    ) -> dict:
        """批量获取多只股票数据"""
        data = {}
        for symbol in symbols:
            df = self.fetch_stock_data(symbol, period, interval)
            if df is not None:
                data[symbol] = df
        return data
```

---

### 7. 创建策略基类 🔶 中优先级

```python
# src/strategy/base.py
from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, List
from ..utils.logger import get_logger

logger = get_logger(__name__)

class BaseStrategy(ABC):
    """策略基类"""
    
    def __init__(self, name: str, **kwargs):
        self.name = name
        self.params = kwargs
        self.positions = {}
        self.trades = []
        logger.info(f"初始化策略: {name}")
    
    @abstractmethod
    def initialize(self):
        """策略初始化"""
        pass
    
    @abstractmethod
    def on_data(self, data: pd.DataFrame) -> Dict:
        """
        处理新数据并生成交易信号
        
        Args:
            data: 市场数据
        
        Returns:
            交易信号字典 {'action': 'buy/sell/hold', 'quantity': int}
        """
        pass
    
    @abstractmethod
    def on_trade(self, trade: Dict):
        """处理成交回报"""
        pass
    
    def get_positions(self) -> Dict:
        """获取当前持仓"""
        return self.positions.copy()
    
    def get_trades(self) -> List:
        """获取交易历史"""
        return self.trades.copy()
```

---

### 8. 创建示例策略 🔶 中优先级

```python
# src/strategy/examples/moving_average.py
import pandas as pd
from ..base import BaseStrategy
from ...utils.logger import get_logger

logger = get_logger(__name__)

class MovingAverageStrategy(BaseStrategy):
    """移动平均线策略"""
    
    def __init__(self, short_window=20, long_window=50, **kwargs):
        super().__init__(name="MovingAverage", **kwargs)
        self.short_window = short_window
        self.long_window = long_window
    
    def initialize(self):
        logger.info(f"移动平均线策略初始化: 短期={self.short_window}, 长期={self.long_window}")
    
    def on_data(self, data: pd.DataFrame) -> Dict:
        if len(data) < self.long_window:
            return {'action': 'hold', 'quantity': 0}
        
        # 计算移动平均线
        short_ma = data['Close'].rolling(window=self.short_window).mean()
        long_ma = data['Close'].rolling(window=self.long_window).mean()
        
        current_short = short_ma.iloc[-1]
        current_long = long_ma.iloc[-1]
        prev_short = short_ma.iloc[-2]
        prev_long = long_ma.iloc[-2]
        
        # 金叉买入，死叉卖出
        if prev_short <= prev_long and current_short > current_long:
            logger.info("检测到金叉，发出买入信号")
            return {'action': 'buy', 'quantity': 100}
        elif prev_short >= prev_long and current_short < current_long:
            logger.info("检测到死叉，发出卖出信号")
            return {'action': 'sell', 'quantity': 100}
        else:
            return {'action': 'hold', 'quantity': 0}
    
    def on_trade(self, trade: Dict):
        self.trades.append(trade)
        logger.info(f"成交: {trade}")
```

---

### 9. 添加测试框架 ⚡ 高优先级

**安装 pytest：**
```bash
uv add --dev pytest pytest-cov
```

**创建示例测试：**

```python
# tests/test_data.py
import pytest
import pandas as pd
from src.data.fetcher import DataFetcher

class TestDataFetcher:
    """数据获取器测试"""
    
    def setup_method(self):
        self.fetcher = DataFetcher()
    
    def test_fetch_single_stock(self):
        """测试获取单只股票数据"""
        df = self.fetcher.fetch_stock_data('AAPL', period='1mo')
        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert not df.empty
        assert 'Close' in df.columns
    
    def test_fetch_invalid_symbol(self):
        """测试无效股票代码"""
        df = self.fetcher.fetch_stock_data('INVALID_SYMBOL_XYZ')
        assert df is None
```

**运行测试：**
```bash
pytest tests/ -v --cov=src --cov-report=html
```

---

## 📅 实施时间表

### Week 1: 基础架构
- Day 1-2: 统一依赖管理，清理重复代码
- Day 3-4: 创建模块化目录结构
- Day 5: 实现配置管理和日志系统

### Week 2: 核心功能
- Day 1-2: 实现数据获取模块
- Day 3-4: 创建策略基类和示例策略
- Day 5: 编写单元测试

### Week 3: 回测引擎
- Day 1-3: 开发基础回测引擎
- Day 4-5: 实现性能指标计算

### Week 4: 完善与文档
- Day 1-2: 实现可视化功能
- Day 3-4: 完善文档和示例
- Day 5: 代码审查和优化

---

## ✅ 验收标准

### 功能验收
- [ ] 能够从 Yahoo Finance 获取股票数据
- [ ] 能够运行至少一个示例策略
- [ ] 能够执行基础回测并生成报告
- [ ] 所有单元测试通过，覆盖率 >80%

### 代码质量
- [ ] 遵循 PEP 8 规范
- [ ] 所有公共函数有 docstring
- [ ] 使用类型注解
- [ ] 通过 flake8 和 mypy 检查

### 文档完整性
- [ ] README 包含完整的安装和使用说明
- [ ] API 文档齐全
- [ ] 提供至少 2 个完整示例

---

## 🎯 成功指标

1. **代码质量**
   - 测试覆盖率 >80%
   - 无严重 linting 错误
   - 代码复杂度适中

2. **功能完整性**
   - 支持至少 3 种经典策略
   - 回测结果准确可靠
   - 可视化图表清晰美观

3. **用户体验**
   - 安装简单（一行命令）
   - 文档清晰易懂
   - 示例代码可直接运行

---

## 📝 备注

- 所有优化应逐步进行，避免一次性大规模重构
- 每个阶段完成后进行代码审查
- 保持向后兼容性
- 定期更新文档
