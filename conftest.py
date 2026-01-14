import logging
import os
from datetime import datetime
import pytest
from pathlib import Path


# 1. 注册自定义配置项（必须）
def pytest_addoption(parser):
    parser.addini("log_file_path", type="string", default="./logs/interface",
                  help="日志文件保存路径（项目根目录相对路径）")
    parser.addini("log_file_level", type="string", default="DEBUG", help="文件日志级别")
    parser.addini("log_file_max_count", type="int", default=10, help="日志文件最大数量")


# 2. 日志配置Fixture（基于项目根目录）
@pytest.fixture(scope="session", autouse=True)
def setup_logging(pytestconfig):
    """
    确保日志路径始终基于项目根目录：
    - pytestconfig.rootdir：pytest 识别的项目根目录（绝对路径）
    - 自动创建目录，无权限问题
    """
    
    # ---------- 关键：获取项目根目录 ----------
    project_root = Path(pytestconfig.rootdir)  # pytest 内置的项目根目录（绝对路径）
    
    # ---------- 读取配置 + 拼接绝对路径 ----------
    # 读取 pyproject.toml 中的相对路径（如 ./logs/interface）
    log_path_relative = pytestconfig.getini("log_file_path")
    # 拼接为「项目根目录 + 相对路径」的绝对路径（避免跑偏）
    log_dir = project_root / log_path_relative
    
    # ---------- 创建目录（无权限问题） ----------
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # ---------- 清理旧日志（限制数量） ----------
    log_files = sorted(log_dir.glob("pytest_api_test_*.log"), key=os.path.getctime)
    if len(log_files) > pytestconfig.getini("log_file_max_count"):
        for old_file in log_files[:-pytestconfig.getini("log_file_max_count")]:
            old_file.unlink()
    
    # ---------- 生成新日志文件路径 ----------
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"pytest_api_test_{timestamp}.log"
    
    # ---------- 配置日志处理器（确保写入） ----------
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)  # 全局级别
    
    # 移除旧的文件处理器
    for handler in root_logger.handlers[:]:
        if isinstance(handler, logging.FileHandler):
            root_logger.removeHandler(handler)
    
    # 添加新的文件处理器
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(
        fmt=pytestconfig.getini("log_cli_format"),
        datefmt=pytestconfig.getini("log_cli_date_format")
    ))
    file_handler.setLevel(getattr(logging, pytestconfig.getini("log_file_level").upper(), logging.DEBUG))
    root_logger.addHandler(file_handler)
    
    yield
    
    # ---------- 清理资源 ----------
    root_logger.removeHandler(file_handler)
    file_handler.close()
