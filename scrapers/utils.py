import logging

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config import CHROME_USER_DATA_DIR, CHROME_PROFILE_DIRECTORY, HEADLESS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)


def create_driver():
    options = Options()
    options.add_argument("--start-maximized")

    if HEADLESS:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")

    if CHROME_USER_DATA_DIR:
        options.add_argument(f"user-data-dir={CHROME_USER_DATA_DIR}")

    if CHROME_PROFILE_DIRECTORY:
        options.add_argument(f"profile-directory={CHROME_PROFILE_DIRECTORY}")

    return webdriver.Chrome(options=options)