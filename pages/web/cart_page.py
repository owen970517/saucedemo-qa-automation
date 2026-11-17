"""장바구니 화면."""
from selenium.webdriver.common.by import By

from pages.web.product import Product
from pages.web.web_page import AppPage


class CartPage(AppPage):
    PATH = "/cart.html"

    CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    ITEM = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    # 아래 4개는 ITEM(장바구니 한 줄) 안에서 찾는다.
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_DESC = (By.CSS_SELECTOR, "[data-test='inventory-item-desc']")
    ITEM_PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    ITEM_QUANTITY = (By.CSS_SELECTOR, "[data-test='item-quantity']")

    # 상품 이름으로 그 줄의 Remove 버튼을 골라야 해서 텍스트 기반 XPath를 쓴다.
    REMOVE_BUTTON_BY_NAME = (
        "//*[@data-test='inventory-item']"
        "[.//*[@data-test='inventory-item-name'][normalize-space()='{name}']]"
        "//button[starts-with(@data-test, 'remove')]"
    )

    # ---------- 동작 ----------

    def remove_item(self, name: str) -> None:
        self.click((By.XPATH, self.REMOVE_BUTTON_BY_NAME.format(name=name)))

    def continue_shopping(self):
        from pages.web.inventory_page import InventoryPage

        self.click(self.CONTINUE_SHOPPING_BUTTON)
        return InventoryPage(self.driver)

    # ---------- 상태 읽기 ----------

    def is_loaded(self) -> bool:
        return self.is_visible(self.CHECKOUT_BUTTON) and self.PATH in self.current_url

    def products(self) -> list[Product]:
        """장바구니에 담긴 상품. 비어 있으면 빈 목록."""
        return [
            Product(
                name=row.find_element(*self.ITEM_NAME).text,
                description=row.find_element(*self.ITEM_DESC).text,
                price=row.find_element(*self.ITEM_PRICE).text,
            )
            for row in self._rows()
        ]

    def quantities(self) -> list[int]:
        """장바구니 각 줄의 수량 (products()와 같은 순서)."""
        return [int(row.find_element(*self.ITEM_QUANTITY).text) for row in self._rows()]

    def _rows(self):
        # 장바구니는 비어 있을 수 있다. 화면 로딩을 버튼으로 확인한 뒤 상품 줄은 기다리지 않고 읽는다.
        self.find(self.CHECKOUT_BUTTON)
        return self.find_present(self.ITEM)
