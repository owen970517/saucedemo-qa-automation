"""결제 2단계: 주문 확인 화면 (상품 목록, 금액 합계)."""
from decimal import Decimal

from selenium.webdriver.common.by import By

from pages.web.checkout_complete_page import CheckoutCompletePage
from pages.web.components.cart_list import CartList
from pages.web.product import Product, parse_price
from pages.web.web_page import AppPage
from utils.reporting import step


class CheckoutOverviewPage(AppPage):
    PATH = "/checkout-step-two.html"

    FINISH_BUTTON = (By.ID, "finish")
    CANCEL_BUTTON = (By.ID, "cancel")
    SUBTOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX_LABEL = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='total-label']")

    def __init__(self, driver):
        super().__init__(driver)
        self.cart_list = CartList(driver)

    # ---------- 동작 ----------

    @step("Finish 클릭 (주문 확정)")
    def finish(self) -> CheckoutCompletePage:
        """Finish를 눌러 주문을 확정한다."""
        self.click(self.FINISH_BUTTON)
        return CheckoutCompletePage(self.driver).arrived()

    @step("주문 확인 단계에서 Cancel 클릭")
    def cancel(self):
        """Cancel을 눌러 상품 목록으로 돌아간다."""
        from pages.web.inventory_page import InventoryPage

        self.click(self.CANCEL_BUTTON)
        return InventoryPage(self.driver).arrived()

    # ---------- 상태 읽기 ----------

    def is_loaded(self) -> bool:
        return self.is_visible(self.FINISH_BUTTON) and self.PATH in self.current_url

    def products(self) -> list[Product]:
        return self.cart_list.products()

    def quantities(self) -> list[int]:
        return self.cart_list.quantities()

    def subtotal(self) -> Decimal:
        """상품 금액 합계. 화면 문구 예: "Item total: $39.98" """
        return parse_price(self.text_of(self.SUBTOTAL_LABEL))

    def tax(self) -> Decimal:
        """세금. 화면 문구 예: "Tax: $3.20" """
        return parse_price(self.text_of(self.TAX_LABEL))

    def total(self) -> Decimal:
        """최종 결제 금액. 화면 문구 예: "Total: $43.18" """
        return parse_price(self.text_of(self.TOTAL_LABEL))
