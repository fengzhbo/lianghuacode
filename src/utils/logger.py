"""
日志工具模块
提供统一的日志记录功能
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

# 默认配置
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DEFAULT_LOG_FILE = "./logs/trading.log"
DEFAULT_MAX_BYTES = 10 * 1024 * 1024  # 10MB
DEFAULT_BACKUP_COUNT = 5


def setup_logger(
    name: Optional[str] = None,
    level: str = DEFAULT_LOG_LEVEL,
    log_file: Optional[str] = None,
) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件路径，如果为 None 则只输出到控制台
    
    Returns:
        配置好的 Logger 对象
    """
    logger = logging.getLogger(name or "lianghuacode")
    
    # 避免重复添加 handler
    if logger.handlers:
        return logger
    
    # 设置日志级别
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(numeric_level)
    
    # 创建格式化器
    formatter = logging.Formatter(DEFAULT_LOG_FORMAT)
    
    # 添加控制台 handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 添加文件 handler（如果指定了日志文件）
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = RotatingFileHandler(
            log_path,
            maxBytes=DEFAULT_MAX_BYTES,
            backupCount=DEFAULT_BACKUP_COUNT,
            encoding="utf-8",
        )
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    获取日志记录器（便捷函数）
    
    Args:
        name: 日志记录器名称，通常使用 __name__
    
    Returns:
        Logger 对象
    """
    return setup_logger(name)


# 创建默认的日志记录器实例
default_logger = get_logger()
