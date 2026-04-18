# 📁 项目文件结构说明

本文档详细说明 Lianghua Code 项目的文件结构和各文件的用途。

---

## 🌳 目录树

```
lianghuacode/
├── 📄 README.md                      # 项目主文档（必读）
├── 📄 QUICKSTART.md                  # 快速开始指南
├── 📄 OPTIMIZATION_PLAN.md           # 优化建议和实施计划
├── 📄 PROJECT_SUMMARY.md             # 项目扫描与优化报告
├── 📄 CONTRIBUTING.md                # 贡献指南
├── 📄 FILE_STRUCTURE.md              # 本文件 - 文件结构说明
│
├── ⚙️  pyproject.toml                # Python 项目配置和依赖
├── 📝 requirements.txt               # 依赖列表（已弃用，保留用于兼容）
├── 🔧 main.py                        # 兼容层入口（导入 src.main）
│
├── 📂 src/                           # 源代码目录
│   ├── __init__.py
│   ├── main.py                       # 主程序入口 ⭐
│   │
│   ├── 📂 config/                    # 配置管理模块
│   │   └── __init__.py
│   │
│   ├── 📂 data/                      # 数据获取和处理模块
│   │   ├── __init__.py
│   │   └── fetcher.py                # 数据获取器 ✅
│   │
│   ├── 📂 strategy/                  # 交易策略模块
│   │   ├── __init__.py
│   │   ├── base.py                   # 策略基类 ✅
│   │   └── 📂 examples/              # 示例策略
│   │       ├── __init__.py
│   │       └── moving_average.py     # 移动平均线策略 ✅
│   │
│   ├── 📂 backtest/                  # 回测引擎模块（待实现）
│   │   └── __init__.py
│   │
│   ├── 📂 execution/                 # 执行层模块（待实现）
│   │   └── __init__.py
│   │
│   ├── 📂 analysis/                  # 分析模块（待实现）
│   │   └── __init__.py
│   │
│   └── 📂 utils/                     # 工具函数模块
│       ├── __init__.py
│       └── logger.py                 # 日志工具 ✅
│
├── 📂 tests/                         # 测试目录
│   ├── __init__.py
│   └── test_data.py                  # 数据模块测试 ✅
│
├── 📂 configs/                       # 配置文件目录
│   └── default.yaml                  # 默认配置 ✅
│
├── 📂 scripts/                       # 辅助脚本
│   └── init_project.py               # 项目初始化脚本 ✅
│
├── 📂 docs/                          # 文档目录（预留）
│
├── 📂 notebooks/                     # Jupyter Notebooks（预留）
│   └── .gitkeep
│
├── 📂 data/                          # 数据目录
│   └── 📂 cache/                     # 数据缓存
│       └── .gitkeep
│
├── 📂 logs/                          # 日志目录
│   └── .gitkeep
│
├── 📂 .github/                       # GitHub 配置
│   └── copilot-instructions.md
│
├── 📂 .vscode/                       # VS Code 配置
│   └── tasks.json
│
├── 📄 .gitignore                     # Git 忽略规则
└── 📂 .venv/                         # 虚拟环境（被 git 忽略）
```

**图例**:
- ✅ = 已实现
- ⭐ = 核心文件
- （待实现）= 规划中但未实现

---

## 📋 文件详细说明

### 📖 文档文件

#### `README.md`
- **用途**: 项目主文档
- **内容**: 
  - 项目介绍和目标
  - 架构设计说明
  - 当前问题与优化建议
  - 技术栈说明
  - 开发规范
  - 下一步行动计划
- **重要性**: ⭐⭐⭐⭐⭐ 必读

#### `QUICKSTART.md`
- **用途**: 快速开始指南
- **内容**:
  - 5分钟上手教程
  - 核心概念介绍
  - 常用命令
  - 学习路径
  - 最佳实践
  - 常见问题
- **重要性**: ⭐⭐⭐⭐⭐ 新手必读

#### `OPTIMIZATION_PLAN.md`
- **用途**: 详细的优化建议文档
- **内容**:
  - 项目现状分析
  - 8个主要问题的详细说明
  - 具体的代码示例
  - 实施时间表
  - 验收标准
- **重要性**: ⭐⭐⭐⭐ 开发者参考

#### `PROJECT_SUMMARY.md`
- **用途**: 项目扫描与优化报告
- **内容**:
  - 初始状态分析
  - 已完成的优化
  - 改进对比
  - 下一步计划
  - 成熟度评估
- **重要性**: ⭐⭐⭐ 了解项目历史

#### `CONTRIBUTING.md`
- **用途**: 贡献指南
- **内容**:
  - 贡献方式
  - 开发环境设置
  - 代码规范
  - 工作流程
  - PR 要求
  - 测试要求
- **重要性**: ⭐⭐⭐⭐ 贡献者必读

#### `FILE_STRUCTURE.md`
- **用途**: 本文件 - 文件结构说明
- **内容**: 所有文件和目录的说明
- **重要性**: ⭐⭐⭐ 快速查找文件

---

### ⚙️ 配置文件

#### `pyproject.toml`
- **用途**: Python 项目配置
- **内容**:
  - 项目元信息（名称、版本、描述）
  - 依赖列表（核心依赖 + 开发依赖）
  - 构建系统配置
  - 工具配置（pytest, black, mypy）
- **重要性**: ⭐⭐⭐⭐⭐

#### `configs/default.yaml`
- **用途**: 应用程序默认配置
- **内容**:
  - 应用设置
  - 数据源配置
  - 交易参数
  - 日志配置
  - 回测参数
- **重要性**: ⭐⭐⭐⭐

#### `.gitignore`
- **用途**: Git 忽略规则
- **内容**: 指定哪些文件不应被版本控制
- **重要性**: ⭐⭐⭐

#### `.vscode/tasks.json`
- **用途**: VS Code 任务配置
- **内容**: 定义 "run-main" 任务
- **重要性**: ⭐⭐ VS Code 用户

---

### 💻 源代码文件

#### `src/main.py` ⭐
- **用途**: 主程序入口
- **功能**: 
  - 演示数据获取
  - 演示策略运行
  - 展示框架用法
- **重要性**: ⭐⭐⭐⭐⭐

#### `main.py`
- **用途**: 兼容层
- **功能**: 从 `src.main` 导入，保持向后兼容
- **重要性**: ⭐⭐

---

### 📦 核心模块

#### `src/utils/logger.py` ✅
- **用途**: 日志工具模块
- **功能**:
  - 统一的日志记录
  - 控制台和文件输出
  - 日志轮转
  - 可配置级别和格式
- **使用示例**:
  ```python
  from src.utils.logger import get_logger
  logger = get_logger(__name__)
  logger.info("这是一条日志")
  ```
- **重要性**: ⭐⭐⭐⭐⭐

#### `src/data/fetcher.py` ✅
- **用途**: 数据获取器
- **功能**:
  - 从 Yahoo Finance 获取数据
  - 智能缓存
  - 批量获取
  - 数据验证
- **使用示例**:
  ```python
  from src.data.fetcher import DataFetcher
  fetcher = DataFetcher()
  df = fetcher.fetch_stock_data('AAPL', period='6mo')
  ```
- **重要性**: ⭐⭐⭐⭐⭐

#### `src/strategy/base.py` ✅
- **用途**: 策略基类
- **功能**:
  - 定义标准接口
  - 持仓管理
  - 交易历史
  - 策略状态管理
- **重要性**: ⭐⭐⭐⭐⭐

#### `src/strategy/examples/moving_average.py` ✅
- **用途**: 示例策略
- **功能**:
  - 移动平均线交叉策略
  - 金叉/死叉检测
  - 完整的策略实现示例
- **重要性**: ⭐⭐⭐⭐

---

### 🧪 测试文件

#### `tests/test_data.py` ✅
- **用途**: 数据模块单元测试
- **测试内容**:
  - 单只股票数据获取
  - 无效股票代码处理
  - 股票代码验证
- **运行方式**: `pytest tests/test_data.py -v`
- **重要性**: ⭐⭐⭐⭐

---

### 🔧 辅助脚本

#### `scripts/init_project.py` ✅
- **用途**: 项目初始化脚本
- **功能**:
  - 创建完整目录结构
  - 生成 __init__.py 文件
  - 创建示例配置
  - 创建 .gitkeep 文件
- **运行方式**: `python scripts/init_project.py`
- **重要性**: ⭐⭐⭐

---

### 📁 空目录说明

以下目录当前为空或仅包含占位文件，为未来功能预留：

- `src/config/` - 配置管理模块（待实现）
- `src/backtest/` - 回测引擎（待实现）
- `src/execution/` - 执行层（待实现）
- `src/analysis/` - 分析模块（待实现）
- `docs/` - 额外文档（预留）
- `notebooks/` - Jupyter notebooks（预留）

---

## 🎯 快速查找指南

### 我想...

**运行程序**
→ 查看 `src/main.py` 或运行 `uv run python src/main.py`

**获取股票数据**
→ 查看 `src/data/fetcher.py`

**创建新策略**
→ 参考 `src/strategy/base.py` 和 `src/strategy/examples/moving_average.py`

**修改配置**
→ 编辑 `configs/default.yaml`

**运行测试**
→ 查看 `tests/` 目录，运行 `pytest tests/ -v`

**了解如何使用**
→ 阅读 `QUICKSTART.md`

**了解项目架构**
→ 阅读 `README.md`

**参与贡献**
→ 阅读 `CONTRIBUTING.md`

**查看优化建议**
→ 阅读 `OPTIMIZATION_PLAN.md`

---

## 📊 文件统计

| 类型 | 数量 | 说明 |
|------|------|------|
| Python 源文件 | 13 | 核心代码 |
| Markdown 文档 | 6 | 项目文档 |
| 配置文件 | 3 | TOML, YAML, JSON |
| 测试文件 | 1 | 单元测试 |
| 辅助脚本 | 1 | 初始化工具 |
| **总计** | **24** | **活跃文件** |

---

## 🔄 更新日志

### 2026-04-18
- ✅ 创建完整的项目文档体系
- ✅ 实现核心功能模块
- ✅ 建立模块化架构
- ✅ 添加测试框架
- ✅ 创建项目初始化脚本

---

## 💡 提示

1. **新增文件时**: 记得更新本文档
2. **删除文件时**: 检查是否有其他文件引用
3. **重构代码时**: 同步更新相关文档
4. **添加依赖时**: 同时更新 `pyproject.toml`

---

*最后更新: 2026-04-18*
