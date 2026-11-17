"""모든 Page Object(웹)와 Screen Object(모바일)의 공통 부모.

요소를 다루는 모든 동작이 여기의 메서드를 거치고, 모든 메서드는 명시적 대기를 먼저 한다.
그래서 개별 Page Object에서는 대기를 신경 쓰지 않아도 되고, time.sleep이 필요 없다.

URL처럼 웹에만 있는 개념은 여기에 두지 않는다 (pages/web/web_page.py 참고).
"""
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import settings
from utils.logger import get_logger

# locator는 (찾는 방법, 값) 튜플이다. 예: (By.ID, "user-name")
Locator = tuple[str, str]


class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = self._new_wait(settings.explicit_wait)
        self.logger = get_logger(type(self).__name__)

    def _new_wait(self, timeout: float) -> WebDriverWait:
        # 화면이 다시 그려지는 순간에는 방금 찾은 요소가 사라져 StaleElementReferenceException이 난다.
        # 이 예외는 "아직 조건이 충족되지 않았다"로 보고, 제한 시간 안에서 조건을 다시 확인한다.
        return WebDriverWait(
            self.driver, timeout, ignored_exceptions=[StaleElementReferenceException]
        )

    # ---------- 요소 찾기 ----------

    def find(self, locator: Locator) -> WebElement:
        """요소가 화면에 보일 때까지 기다렸다가 반환한다."""
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator: Locator) -> list[WebElement]:
        """조건에 맞는 요소가 모두 보일 때까지 기다렸다가 목록으로 반환한다."""
        return self.wait.until(EC.visibility_of_all_elements_located(locator))

    def find_present(self, locator: Locator) -> list[WebElement]:
        """기다리지 않고 지금 화면에 있는 요소만 반환한다. 없으면 빈 목록.

        "없는 것이 정상일 수 있는 요소"(빈 장바구니의 상품, 0개일 때 사라지는 배지)에 쓴다.
        이런 요소를 find()로 찾으면 없을 때마다 대기 시간을 다 쓰고 예외가 난다.
        호출 전에 화면 자체가 로딩됐는지는 다른 요소로 먼저 확인해야 한다.
        """
        return self.driver.find_elements(*locator)

    # ---------- 동작 ----------

    def click(self, locator: Locator) -> None:
        """요소가 클릭 가능해질 때까지 기다렸다가 클릭한다."""
        self.logger.info("click: %s", locator)
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator: Locator, text: str) -> None:
        """입력란을 비우고 텍스트를 입력한다."""
        # 비밀번호가 로그에 남지 않도록 입력값은 기록하지 않는다.
        self.logger.info("type: %s", locator)
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    # ---------- 상태 읽기 ----------

    def text_of(self, locator: Locator) -> str:
        return self.find(locator).text

    def is_visible(self, locator: Locator, timeout: float | None = None) -> bool:
        """요소가 timeout 안에 보이면 True, 아니면 False (예외를 던지지 않는다)."""
        wait = self.wait if timeout is None else self._new_wait(timeout)
        try:
            wait.until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def is_gone(self, locator: Locator, timeout: float | None = None) -> bool:
        """요소가 timeout 안에 사라지면(또는 처음부터 없으면) True."""
        wait = self.wait if timeout is None else self._new_wait(timeout)
        try:
            wait.until(EC.invisibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False
