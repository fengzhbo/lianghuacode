#!/usr/bin/env python3
"""
项目结构初始化脚本
运行此脚本将创建完整的模块化目录结构
"""

import os
from pathlib import Path

def create_directory_structure():
    """创建项目目录结构"""
    
    # 定义目录结构
    directories = [
        # 核心模块
        "src/config",
        "src/data",
        "src/strategy/examples",
        "src/backtest",
        "src/execution",
        "src/analysis",
        "src/utils",
        
        # 测试
        "tests",
        
        # 配置
        "configs",
        
        # 文档
        "docs",
        
        # Jupyter notebooks
        "notebooks",
        
        # 数据缓存
        "data/cache",
        
        # 日志
        "logs",
    ]
    
    # 创建目录
    print("📁 创建目录结构...")
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {dir_path}")
    
    # 创建 __init__.py 文件
    print("\n📄 创建 __init__.py 文件...")
    init_files = [
        "src/__init__.py",
        "src/config/__init__.py",
        "src/data/__init__.py",
        "src/strategy/__init__.py",
        "src/strategy/examples/__init__.py",
        "src/backtest/__init__.py",
        "src/execution/__init__.py",
        "src/analysis/__init__.py",
        "src/utils/__init__.py",
        "tests/__init__.py",
    ]
    
    for init_file in init_files:
        if not os.path.exists(init_file):
            Path(init_file).touch()
            print(f"  ✓ {init_file}")
    
    # 创建示例配置文件
    print("\n⚙️  创建示例配置文件...")
    config_content = """# Lianghua Code 配置文件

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
"""
    
    config_path = Path("configs/default.yaml")
    if not config_path.exists():
        config_path.write_text(config_content, encoding='utf-8')
        print(f"  ✓ configs/default.yaml")
    
    # 创建 .gitkeep 文件（用于空目录的 git 跟踪）
    print("\n📝 创建 .gitkeep 文件...")
    gitkeep_dirs = ["data/cache", "logs", "notebooks"]
    for dir_path in gitkeep_dirs:
        gitkeep = Path(dir_path) / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.touch()
            print(f"  ✓ {dir_path}/.gitkeep")
    
    print("\n✅ 项目结构初始化完成！")
    print("\n下一步：")
    print("  1. 查看 README.md 了解项目概况")
    print("  2. 查看 QUICKSTART.md 快速开始")
    print("  3. 运行: uv pip install -e . 安装依赖")
    print("  4. 开始开发你的量化交易策略！")

if __name__ == "__main__":
    create_directory_structure()
