"""전체 테스트 공통 설정: CLI 옵션과 driver fixture."""
import pytest

from config.settings import SUPPORTED_BROWSERS, SUPPORTED_PLATFORMS, settings
from utils.driver_factory import create_driver


def pytest_addoption(parser):
    group = parser.getgroup("qa-automation")
    group.addoption("--platform", choices=SUPPORTED_PLATFORMS, default=None,
                    help="실행 플랫폼 (기본: 환경변수 PLATFORM 또는 web)")
    group.addoption("--browser", choices=SUPPORTED_BROWSERS, default=None,
                    help="브라우저 (기본: 환경변수 BROWSER 또는 chrome)")
    group.addoption("--headless", action="store_true", default=None,
                    help="브라우저 창을 띄우지 않고 실행")
    group.addoption("--base-url", default=None,
                    help="테스트 대상 URL (기본: 환경변수 BASE_URL)")


def pytest_configure(config):
    """CLI 옵션이 주어진 경우에만 settings 값을 덮어쓴다 (CLI > 환경변수 > 기본값)."""
    if config.getoption("--platform"):
        settings.platform = config.getoption("--platform")
    if config.getoption("--browser"):
        settings.browser = config.getoption("--browser")
    if config.getoption("--headless"):
        settings.headless = True
    if config.getoption("--base-url"):
        settings.base_url = config.getoption("--base-url").rstrip("/")


@pytest.fixture
def driver():
    """테스트마다 새 브라우저를 열고, 테스트가 끝나면(실패해도) 닫는다.

    function scope라서 쿠키·장바구니 같은 상태가 다음 테스트로 넘어가지 않는다.
    속도보다 테스트 독립성을 우선한 선택이다.
    """
    driver = create_driver(settings.platform, settings.browser, settings.headless)
    yield driver
    driver.quit()
