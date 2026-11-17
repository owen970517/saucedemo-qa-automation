"""로그인 화면."""
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from pages.web.inventory_page import InventoryPage
from pages.web.web_page import WebPage
from utils.reporting import step


class LoginPage(WebPage):
    PATH = ""

    # locator: id가 있으면 id, 없으면 테스트 전용 속성(data-test)을 쓴다.
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    ERROR_CLOSE_BUTTON = (By.CSS_SELECTOR, "[data-test='error-button']")

    # ---------- 동작 ----------

    def login(self, username: str, password: str) -> InventoryPage:
        """로그인에 성공할 것으로 기대하는 경우. 다음 화면(상품 목록)을 반환한다."""
        self._submit(username, password)
        return InventoryPage(self.driver).arrived()

    def login_expecting_failure(self, username: str, password: str) -> "LoginPage":
        """로그인에 실패할 것으로 기대하는 경우. 화면이 바뀌지 않으므로 자기 자신을 반환한다."""
        self._submit(username, password)
        return self

    @step("Enter 키로 로그인 시도: 아이디 '{username}'")
    def login_with_enter_key(self, username: str, password: str) -> InventoryPage:
        """Login 버튼 대신 비밀번호 입력란에서 Enter를 눌러 제출한다."""
        self.type(self.USERNAME_INPUT, username)
        self.type(self.PASSWORD_INPUT, password)
        self.find(self.PASSWORD_INPUT).send_keys(Keys.ENTER)
        return InventoryPage(self.driver).arrived()

    @step("오류 메시지 닫기")
    def close_error(self) -> None:
        self.click(self.ERROR_CLOSE_BUTTON)

    @step("로그인 시도: 아이디 '{username}'")
    def _submit(self, username: str, password: str) -> None:
        self.type(self.USERNAME_INPUT, username)
        self.type(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    # ---------- 상태 읽기 ----------

    def is_loaded(self) -> bool:
        return self.is_visible(self.LOGIN_BUTTON)

    def error_message(self) -> str:
        return self.text_of(self.ERROR_MESSAGE)

    def is_error_gone(self) -> bool:
        return self.is_gone(self.ERROR_MESSAGE)

    def username_value(self) -> str:
        """아이디 입력란에 현재 들어 있는 값."""
        return self.find(self.USERNAME_INPUT).get_attribute("value")
