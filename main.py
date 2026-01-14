# This is a sample Python script.
import logging

from utils.yaml_loader import load_yaml_config
logger = logging.getLogger(__name__)

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.


def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    config_data = load_yaml_config("D:\interfaceTest\config\config.yaml")
    logger.info(f"已加载：{config_data}")
    logger.info("===== 测试 INFO 级日志 =====")
    logger.info("===== 测试 INFO 级日志 =====")
    logger.info("===== 测试 INFO 级日志 =====")
    print_hi('PyCharm')
    
# See PyCharm help at https://www.jetbrains.com/help/pycharm/
