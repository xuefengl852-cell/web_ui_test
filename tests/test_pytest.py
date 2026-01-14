import logging

from utils.init_drive import get_driver_path, init_driver

logger = logging.getLogger(__name__)


def test_dda():
    driver = init_driver()
    logger.info(f"汉王科技")