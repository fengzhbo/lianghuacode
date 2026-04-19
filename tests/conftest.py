"""
Pytest 配置文件
用于设置测试环境的 Python 路径
"""

import sys
from pathlib import Path

# 将 src 目录添加到 Python 路径
# 这样测试代码可以使用与主程序相同的导入方式
src_path = Path(__file__).parent.parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

# 为了运行示例，我们也需要确保在执行示例脚本时能找到模块
# 这在直接运行示例时是必要的