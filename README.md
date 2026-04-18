# Lianghua Code - 量化交易项目

## 📋 项目概述

**Lianghua Code** 是一个基于 Python 的量化交易框架，旨在提供完整的量化交易开发环境，包括数据获取、策略开发、回测分析和实盘执行等功能。

### 项目目标
- 提供模块化的量化交易开发框架
- 支持多种数据源接入（Yahoo Finance等）
- 实现灵活的交易策略开发接口
- 提供完善的回测和分析工具
- 支持可视化和报告生成

---

## 🏗️ 项目架构

### 当前状态
项目处于**初始脚手架阶段**，需要进一步完善模块化设计和核心功能实现。

### 目标架构
```
lianghuacode/
├── src/
│   ├── __init__.py
│   ├── main.py                 # 程序入口
│   ├── config/                 # 配置管理
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── data/                   # 数据层
│   │   ├── __init__.py
│   │   ├── fetcher.py         # 数据获取器
│   │   ├── processor.py       # 数据处理
│   │   └── storage.py         # 数据存储
│   ├── strategy/              # 策略层
│   │   ├── __init__.py
│   │   ├── base.py            # 策略基类
│   │   └── examples/          # 示例策略
│   ├── backtest/              # 回测引擎
│   │   ├── __init__.py
│   │   ├── engine.py          # 回测引擎
│   │   └── metrics.py         # 性能指标
│   ├── execution/             # 执行层
│   │   ├── __init__.py
│   │   └── broker.py          # 经纪商接口
│   ├── analysis/              # 分析模块
│   │   ├── __init__.py
│   │   └── visualization.py   # 可视化
│   └── utils/                 # 工具函数
│       ├── __init__.py
│       ├── logger.py          # 日志工具
│       └── helpers.py         # 辅助函数
├── tests/                     # 测试目录
│   ├── __init__.py
│   ├── test_data.py
│   ├── test_strategy.py
│   └── test_backtest.py
├── configs/                   # 配置文件
│   ├── default.yaml
│   └── production.yaml
├── docs/                      # 文档
│   └── README.md
├── notebooks/                 # Jupyter笔记本
├── pyproject.toml             # 项目配置
├── requirements.txt           # 依赖列表（待废弃）
└── README.md                  # 项目说明
```

---

## ⚠️ 当前问题与优化建议

### 1. 依赖管理混乱
**问题：**
- `pyproject.toml` 中 `dependencies` 为空数组
- `requirements.txt` 列出了5个包但没有版本号
- 两个文件内容不一致

**解决方案：**
```toml
# pyproject.toml 应该包含所有依赖
[project]
dependencies = [
    "pandas>=2.0.0",
    "numpy>=1.24.0",
    "matplotlib>=3.7.0",
    "scipy>=1.10.0",
    "yfinance>=0.2.0",
    "pytest>=7.4.0",
    "pyyaml>=6.0",
]
```

**行动：** 统一使用 `pyproject.toml` 管理依赖，删除或标记 `requirements.txt` 为弃用。

---

### 2. 代码结构不合理
**问题：**
- 根目录和 `src/` 下都有 `main.py`，功能重复
- 缺少模块化设计
- 没有清晰的职责分离

**解决方案：**
- 保留 `src/main.py` 作为唯一入口
- 删除根目录的 `main.py` 或将其改为导入 `src.main`
- 按照目标架构创建模块目录

---

### 3. 缺少核心功能模块
**需要实现的模块：**

#### 数据层 (data/)
- 数据获取器：从 Yahoo Finance 等源获取股票数据
- 数据处理器：清洗、转换、标准化数据
- 数据存储：本地缓存和历史数据管理

#### 策略层 (strategy/)
- 策略基类：定义标准接口（初始化、信号生成、仓位管理等）
- 示例策略：移动平均线、MACD、布林带等经典策略

#### 回测引擎 (backtest/)
- 回测执行器：模拟交易过程
- 性能指标：夏普比率、最大回撤、胜率等
- 报告生成：生成回测报告

#### 执行层 (execution/)
- 经纪商接口抽象
- 订单管理
- 风险控制

#### 分析模块 (analysis/)
- 可视化图表：K线图、收益曲线、持仓分布等
- 统计分析

---

### 4. 缺少测试框架
**问题：** 没有测试目录和测试文件

**解决方案：**
- 添加 `pytest` 作为测试框架
- 创建 `tests/` 目录
- 为核心模块编写单元测试
- 设置测试覆盖率目标（建议 >80%）

---

### 5. 缺少配置管理
**问题：** 没有配置文件管理系统

**解决方案：**
- 使用 YAML 或 JSON 格式存储配置
- 支持多环境配置（开发、测试、生产）
- 实现配置验证和默认值处理

示例配置结构：
```yaml
# configs/default.yaml
data:
  source: "yahoo"
  cache_dir: "./data/cache"
  
trading:
  initial_capital: 100000
  commission_rate: 0.001
  
logging:
  level: "INFO"
  file: "./logs/trading.log"
```

---

### 6. 缺少日志系统
**问题：** 没有日志记录机制

**解决方案：**
- 使用 Python 标准 `logging` 模块
- 实现分级日志（DEBUG, INFO, WARNING, ERROR）
- 支持文件和控制台输出
- 添加日志轮转和归档

---

### 7. 缺少异常处理
**问题：** 当前代码没有任何异常处理

**解决方案：**
- 定义自定义异常类
- 在关键位置添加 try-except 块
- 实现优雅的错误恢复机制
- 记录详细的错误信息

---

### 8. 文档不完善
**问题：** README 过于简单

**解决方案：**
- 添加详细的安装指南
- 提供快速开始教程
- 编写 API 文档
- 添加示例代码和使用说明

---

## 🚀 快速开始

### 环境准备

1. **安装 uv（推荐）**
```bash
pip install uv
```

2. **创建虚拟环境**
```bash
uv venv
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate     # Windows
```

3. **安装依赖**
```bash
uv pip install -e .
```

### 运行项目

```bash
# 使用 uv 运行
uv run python src/main.py

# 或使用 VS Code 任务
# Ctrl+Shift+P -> Tasks: Run Task -> run-main
```

---

## 📝 开发规范

### 代码风格
- 遵循 PEP 8 规范
- 使用类型注解（Type Hints）
- 函数和类需要 docstring
- 变量命名使用 snake_case
- 类名使用 PascalCase

### Git 工作流
- 主分支：`main`
- 功能分支：`feature/<功能名>`
- 修复分支：`fix/<问题描述>`
- 提交信息格式：`<类型>: <简短描述>`
  - 类型：feat, fix, docs, style, refactor, test, chore

### 测试要求
- 所有新功能必须包含单元测试
- 保持测试覆盖率 >80%
- 运行测试：`pytest tests/ -v --cov=src`

---

## 📦 技术栈

### 核心依赖
- **pandas**: 数据处理和分析
- **numpy**: 数值计算
- **matplotlib**: 数据可视化
- **scipy**: 科学计算和统计
- **yfinance**: Yahoo Finance 数据接口

### 开发工具
- **uv**: 快速的 Python 包管理器
- **pytest**: 测试框架
- **black**: 代码格式化
- **flake8**: 代码检查
- **mypy**: 类型检查

---

## 🎯 下一步行动计划

### Phase 1: 基础架构搭建（优先级：高）
- [ ] 重构项目目录结构
- [ ] 统一依赖管理（更新 pyproject.toml）
- [ ] 创建配置管理系统
- [ ] 实现日志系统
- [ ] 添加基础异常处理

### Phase 2: 核心功能开发（优先级：高）
- [ ] 实现数据获取模块
- [ ] 创建策略基类
- [ ] 开发简单的示例策略（如移动平均线）
- [ ] 实现基础回测引擎

### Phase 3: 完善与优化（优先级：中）
- [ ] 添加性能指标计算
- [ ] 实现可视化功能
- [ ] 编写单元测试
- [ ] 完善文档

### Phase 4: 高级功能（优先级：低）
- [ ] 多数据源支持
- [ ] 实时交易接口
- [ ] 风险管理模块
- [ ] 策略优化器

---

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：
1. Fork 本仓库
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

---

## 📞 联系方式

如有问题或建议，请提交 Issue 或联系项目维护者。
