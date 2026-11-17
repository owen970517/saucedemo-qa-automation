"""웹 Page Object의 공통 부모.

BasePage에 URL·페이지 제목처럼 웹에만 있는 기능을 더한다.
모바일 앱 화면에는 URL이 없으므로 BasePage가 아니라 여기에 둔다.
"""
from selenium.webdriver.support import expected_conditions as EC

from config.settings import settings
from pages.base_page import BasePage
from pages.web.components.header import Header


class WebPage(BasePage):
    # 각 페이지가 자신의 경로로 덮어쓴다. 예: "/inventory.html"
    PATH = ""

    def open(self):
        """이 페이지의 URL로 직접 이동하고 자기 자신을 반환한다."""
        url = settings.base_url + self.PATH
        self.logger.info("open: %s", url)
        self.driver.get(url)
        return self

    def go_back(self) -> None:
        """브라우저 뒤로가기."""
        self.logger.info("go back")
        self.driver.back()

    def refresh(self) -> None:
        """브라우저 새로고침."""
        self.logger.info("refresh")
        self.driver.refresh()

    @property
    def current_url(self) -> str:
        return self.driver.current_url

    @property
    def title(self) -> str:
        return self.driver.title

    def wait_for_url_contains(self, fragment: str) -> bool:
        """URL에 fragment가 포함될 때까지 기다린다. 시간 초과면 TimeoutException."""
        return self.wait.until(EC.url_contains(fragment))


class AppPage(WebPage):
    """로그인 후 화면의 공통 부모. 모든 화면 상단에 있는 헤더를 `self.header`로 가진다."""

    def __init__(self, driver):
        super().__init__(driver)
        self.header = Header(driver)
