"""WebDriver 생성 담당.

테스트와 fixture는 create_driver()만 호출한다. 브라우저별 옵션은 이 파일 안에만 있으므로
브라우저나 플랫폼(모바일)을 추가할 때 이 파일만 고치면 된다.

드라이버 실행 파일(chromedriver, geckodriver)은 Selenium 4.6+에 내장된
Selenium Manager가 설치된 브라우저 버전에 맞춰 자동으로 준비한다.
"""
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver

from config.settings import SUPPORTED_BROWSERS, settings
from utils.logger import get_logger

logger = get_logger(__name__)


def create_driver(platform: str, browser: str, headless: bool) -> WebDriver:
    """플랫폼에 맞는 드라이버를 만들어 반환한다."""
    logger.info("드라이버 생성: platform=%s, browser=%s, headless=%s", platform, browser, headless)

    if platform == "web":
        return _create_web_driver(browser, headless)
    if platform == "mobile":
        # 추후 Appium 드라이버 생성 함수를 여기에 연결한다.
        raise NotImplementedError("모바일(Appium) 드라이버는 아직 구현하지 않았습니다.")
    raise ValueError(f"지원하지 않는 platform: {platform}")


def _create_web_driver(browser: str, headless: bool) -> WebDriver:
    creators = {
        "chrome": _create_chrome,
        "firefox": _create_firefox,
    }
    if browser not in creators:
        raise ValueError(f"지원하지 않는 browser: {browser} (가능: {', '.join(SUPPORTED_BROWSERS)})")

    driver = creators[browser](headless)

    # 대기는 explicit wait(WebDriverWait)만 쓴다.
    # implicit wait와 섞으면 대기 시간이 예측 불가능하게 늘어나므로 0으로 고정한다.
    driver.implicitly_wait(0)
    driver.set_page_load_timeout(settings.page_load_timeout)
    # 창 크기를 고정해 반응형 레이아웃 차이로 결과가 달라지는 것을 막는다.
    driver.set_window_size(settings.window_width, settings.window_height)
    return driver


def _create_chrome(headless: bool) -> WebDriver:
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    # Chrome 비밀번호 관리자를 끈다.
    # 테스트 계정 비밀번호가 공개된 값이라 "유출된 비밀번호" 경고 팝업이 떠서
    # 화면 클릭을 가로막기 때문이다.
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )
    return webdriver.Chrome(options=options)


def _create_firefox(headless: bool) -> WebDriver:
    options = webdriver.FirefoxOptions()
    if headless:
        options.add_argument("-headless")
    return webdriver.Firefox(options=options)
