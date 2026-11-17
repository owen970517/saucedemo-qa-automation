"""결제 1단계: 배송 정보 입력 화면."""
from selenium.webdriver.common.by import By

from pages.web.checkout_overview_page import CheckoutOverviewPage
from pages.web.web_page import AppPage
from utils.reporting import step


class CheckoutInfoPage(AppPage):
    PATH = "/checkout-step-one.html"

    FIRST_NAME_INPUT = (By.ID, "first-name")
    LAST_NAME_INPUT = (By.ID, "last-name")
    POSTAL_CODE_INPUT = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    CANCEL_BUTTON = (By.ID, "cancel")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    # ---------- 동작 ----------

    def continue_to_overview(self, first_name: str, last_name: str, postal_code: str) -> CheckoutOverviewPage:
        """정보를 입력하고 Continue. 다음 단계로 넘어갈 것으로 기대하는 경우."""
        self._submit(first_name, last_name, postal_code)
        return CheckoutOverviewPage(self.driver).arrived()

    def continue_expecting_failure(self, first_name: str, last_name: str, postal_code: str) -> "CheckoutInfoPage":
        """정보를 입력하고 Continue. 검증 오류로 이 화면에 머물 것으로 기대하는 경우."""
        self._submit(first_name, last_name, postal_code)
        return self

    @step("정보 입력 단계에서 Cancel 클릭")
    def cancel(self):
        """Cancel을 눌러 장바구니 화면으로 돌아간다."""
        from pages.web.cart_page import CartPage

        self.click(self.CANCEL_BUTTON)
        return CartPage(self.driver).arrived()

    @step("배송 정보 입력 후 Continue: '{first_name}' / '{last_name}' / '{postal_code}'")
    def _submit(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.type(self.FIRST_NAME_INPUT, first_name)
        self.type(self.LAST_NAME_INPUT, last_name)
        self.type(self.POSTAL_CODE_INPUT, postal_code)
        self.click(self.CONTINUE_BUTTON)

    # ---------- 상태 읽기 ----------

    def is_loaded(self) -> bool:
        return self.is_visible(self.CONTINUE_BUTTON) and self.PATH in self.current_url

    def error_message(self) -> str:
        return self.text_of(self.ERROR_MESSAGE)
