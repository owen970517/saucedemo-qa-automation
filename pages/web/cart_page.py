"""장바구니 화면."""
from selenium.webdriver.common.by import By

from pages.web.components.cart_list import CartList
from pages.web.product import Product
from pages.web.web_page import AppPage
from utils.reporting import step


class CartPage(AppPage):
    PATH = "/cart.html"

    CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping")
    CHECKOUT_BUTTON = (By.ID, "checkout")

    # 상품 이름으로 그 줄의 Remove 버튼을 골라야 해서 텍스트 기반 XPath를 쓴다.
    REMOVE_BUTTON_BY_NAME = (
        "//*[@data-test='inventory-item']"
        "[.//*[@data-test='inventory-item-name'][normalize-space()='{name}']]"
        "//button[starts-with(@data-test, 'remove')]"
    )

    def __init__(self, driver):
        super().__init__(driver)
        self.cart_list = CartList(driver)

    # ---------- 동작 ----------

    @step("장바구니에서 상품 빼기: {name}")
    def remove_item(self, name: str) -> None:
        self.click((By.XPATH, self.REMOVE_BUTTON_BY_NAME.format(name=name)))

    @step("Continue Shopping 클릭")
    def continue_shopping(self):
        from pages.web.inventory_page import InventoryPage

        self.click(self.CONTINUE_SHOPPING_BUTTON)
        return InventoryPage(self.driver).arrived()

    @step("Checkout 클릭")
    def checkout(self):
        """Checkout을 눌러 배송 정보 입력 화면으로 이동한다."""
        from pages.web.checkout_info_page import CheckoutInfoPage

        self.click(self.CHECKOUT_BUTTON)
        return CheckoutInfoPage(self.driver).arrived()

    # ---------- 상태 읽기 ----------

    def is_loaded(self) -> bool:
        return self.is_visible(self.CHECKOUT_BUTTON) and self.PATH in self.current_url

    def products(self) -> list[Product]:
        """장바구니에 담긴 상품. 비어 있으면 빈 목록."""
        return self.cart_list.products()

    def quantities(self) -> list[int]:
        """장바구니 각 줄의 수량 (products()와 같은 순서)."""
        return self.cart_list.quantities()
