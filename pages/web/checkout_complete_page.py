"""결제 3단계: 주문 완료 화면."""
from selenium.webdriver.common.by import By

from pages.web.web_page import AppPage
from utils.reporting import step


class CheckoutCompletePage(AppPage):
    PATH = "/checkout-complete.html"

    CONFIRMATION_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")
    BACK_HOME_BUTTON = (By.ID, "back-to-products")

    # ---------- 동작 ----------

    @step("Back Home 클릭")
    def back_home(self):
        """Back Home을 눌러 상품 목록으로 돌아간다."""
        from pages.web.inventory_page import InventoryPage

        self.click(self.BACK_HOME_BUTTON)
        return InventoryPage(self.driver).arrived()

    # ---------- 상태 읽기 ----------

    def is_loaded(self) -> bool:
        return self.is_visible(self.CONFIRMATION_HEADER) and self.PATH in self.current_url

    def confirmation_text(self) -> str:
        """주문 완료 문구. 예: "Thank you for your order!" """
        return self.text_of(self.CONFIRMATION_HEADER)
