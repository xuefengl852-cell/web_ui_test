import logging
import os
import platform  # 识别操作系统

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
# 新增：导入Service类（适配Selenium 4.10+）
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService

from utils.yaml_loader import load_yaml_config

# 加载配置
config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../config/config.yaml'))
config = load_yaml_config(config_path)
logger = logging.getLogger(__name__)


# 获取驱动路径（核心，逻辑不变）
def get_driver_path(browser_type):
    """根据浏览器类型和操作系统，返回对应的驱动路径"""
    # 项目根目录下的drivers文件夹
    drivers_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../drivers'))
    # 识别操作系统
    system = platform.system().lower()
    
    # 驱动文件名映射
    driver_names = {
        "chrome": {
            "windows": "chromedriver.exe",
            "linux": "chromedriver",
            "darwin": "chromedriver"  # Mac系统
        },
        "firefox": {
            "windows": "geckodriver.exe",
            "linux": "geckodriver",
            "darwin": "geckodriver"
        },
        "edge": {
            "windows": "msedgedriver.exe",
            "linux": "msedgedriver",
            "darwin": "msedgedriver"
        }
    }
    
    # 校验浏览器类型
    if browser_type not in driver_names:
        raise ValueError(f"不支持的浏览器：{browser_type}")
    # 校验操作系统
    if system not in driver_names[browser_type]:
        raise Exception(f"不支持的操作系统：{system}")
    
    # 拼接驱动完整路径
    driver_name = driver_names[browser_type][system]
    driver_path = os.path.join(drivers_dir, driver_name)
    
    # 校验驱动文件是否存在
    if not os.path.exists(driver_path):
        raise Exception(f"驱动文件不存在：{driver_path}\n请检查drivers目录下是否有 {driver_name}")
    
    return driver_path


def init_driver():
    """Web 自动化驱动初始化（支持多浏览器+动态URL+指定驱动路径，适配Selenium 4.10+）"""
    # 1. 读取环境和URL（保留原有逻辑）
    current_env = config.get('current_env', 'test').lower()
    environments = config.get('environments', {})
    if current_env not in environments:
        raise ValueError(f"当前环境 {current_env} 不在配置中！可选：{list(environments.keys())}")
    base_url = environments[current_env].get('base_url')
    if not base_url:
        raise Exception(f"环境 {current_env} 未配置 base_url！")
    
    # 2. 加载Web配置
    web_config = config.get('web', {})
    browser_type = web_config.get('browser', 'chrome').lower()
    implicit_wait = web_config.get('implicit_wait', 10)
    
    # 3. 获取驱动路径
    driver_path = get_driver_path(browser_type)
    
    # 4. 初始化驱动（核心修改：用Service类传递驱动路径）
    driver = None
    try:
        if browser_type == 'chrome':
            options = ChromeOptions()
            if web_config.get('headless'):
                options.add_argument('--headless=new')
            options.add_argument('--start-maximized')
            options.add_argument('--disable-images')
            options.add_argument('--ignore-certificate-errors')
            # 新增Service类，替换executable_path
            service = ChromeService(executable_path=driver_path)
            driver = webdriver.Chrome(service=service, options=options)
        
        elif browser_type == 'firefox':
            options = FirefoxOptions()
            if web_config.get('headless'):
                options.add_argument('--headless')
            options.add_argument('--start-maximized')
            options.set_preference('permissions.default.image', 2)
            options.set_preference('security.ssl.error_handler', 'ignore')
            service = FirefoxService(executable_path=driver_path)
            driver = webdriver.Firefox(service=service, options=options)
        
        elif browser_type == 'edge':
            options = EdgeOptions()
            if web_config.get('headless'):
                options.add_argument('--headless=new')
            options.add_argument('--start-maximized')
            options.add_argument('--disable-images')
            options.add_argument('--ignore-certificate-errors')
            service = EdgeService(executable_path=driver_path)
            driver = webdriver.Edge(service=service, options=options)
        
        else:
            raise ValueError(f"不支持的浏览器类型：{browser_type}")
    
    except WebDriverException as e:
        logger.error(f"{browser_type} 驱动初始化失败：{str(e)}")
        raise Exception(
            f"驱动启动失败，请检查：\n"
            f"1. 驱动路径：{driver_path}\n"
            f"2. 驱动版本和浏览器版本是否匹配\n"
            f"3. 驱动文件是否有执行权限（Linux/Mac）"
        ) from e
    
    # 5. 启动校验（保留原有逻辑）
    try:
        driver.get(base_url)
        if not driver.current_url.startswith(base_url.rstrip('/')):
            logger.error(f"初始化失败：预期URL {base_url}，实际 {driver.current_url}")
            raise Exception(f"未成功访问 {current_env} 环境 URL：{base_url}")
        logger.info(f"初始化成功：{browser_type} + {current_env} 环境 {base_url}")
    except Exception as e:
        logger.error(f"访问URL失败：{str(e)}")
        driver.quit()
        raise
    
    # 6. 隐式等待
    driver.implicitly_wait(implicit_wait)
    return driver