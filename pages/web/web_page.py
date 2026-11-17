"""웹 Page Object의 공통 부모.

BasePage에 URL·페이지 제목처럼 웹에만 있는 기능을 더한다.
모바일 앱 화면에는 URL이 없으므로 BasePage가 아니라 여기에 둔다.
"""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

from config.settings import settings
from pages.base_page import BasePage
from pages.web.components.header import Header
from utils.reporting import step


class WebPage(BasePage):
    # 각 페이지가 자신의 경로로 덮어쓴다. 예: "/inventory.html"
    PATH = ""

    @step("화면 열기 (URL 직접 이동)")
    def open(self):
        """이 페이지의 URL로 직접 이동하고 자기 자신을 반환한다."""
        url = settings.base_url + self.PATH
        self.logger.info("open: %s", url)
        self.driver.get(url)
        return self

    def arrived(self):
        """브라우저가 이 화면의 URL에 도착할 때까지 기다린 뒤 자기 자신을 반환한다.

        화면 이동 메서드는 모두 `return 다음화면(self.driver).arrived()`로 끝난다.
        이동이 끝나기 전에 다음 동작을 하면, 이전 화면에 남아 있는 같은 locator의 요소를
        잘못 누를 수 있기 때문이다 (예: 상품 목록과 장바구니에 모두 있는 Remove 버튼).

        도착하지 못해도 예외를 던지지 않는다. 성공·실패 판정은 테스트의 assert가 한다.
        """
        try:
            self.wait.until(lambda _: self.is_current_page())
        except TimeoutException:
            self.logger.warning("화면 이동 대기 시간 초과: 현재 URL=%s", self.current_url)
        return self

    def is_current_page(self) -> bool:
        """지금 URL이 이 화면의 URL이면 True (기다리지 않는다)."""
        if self.PATH:
            return self.PATH in self.current_url
        return self.current_url.rstrip("/") == settings.base_url

    @step("브라우저 뒤로가기")
    def go_back(self) -> None:
        """브라우저 뒤로가기."""
        self.logger.info("go back")
        self.driver.back()

    @step("새로고침")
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
