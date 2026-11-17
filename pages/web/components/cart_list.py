"""담은 상품 목록(수량·이름·설명·가격).

장바구니 화면과 주문 확인 화면에 같은 구조로 나오므로 컴포넌트로 분리했다.
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.web.product import Product


class CartList(BasePage):
    CONTAINER = (By.CSS_SELECTOR, "[data-test='cart-list']")
    ITEM = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    # 아래 4개는 ITEM(상품 한 줄) 안에서 찾는다.
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_DESC = (By.CSS_SELECTOR, "[data-test='inventory-item-desc']")
    ITEM_PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    ITEM_QUANTITY = (By.CSS_SELECTOR, "[data-test='item-quantity']")

    def products(self) -> list[Product]:
        """담긴 상품. 비어 있으면 빈 목록."""
        return [
            Product(
                name=row.find_element(*self.ITEM_NAME).text,
                description=row.find_element(*self.ITEM_DESC).text,
                price=row.find_element(*self.ITEM_PRICE).text,
            )
            for row in self._rows()
        ]

    def quantities(self) -> list[int]:
        """각 줄의 수량 (products()와 같은 순서)."""
        return [int(row.find_element(*self.ITEM_QUANTITY).text) for row in self._rows()]

    def _rows(self):
        # 목록은 비어 있을 수 있다. 목록 영역이 보이는지 확인한 뒤 상품 줄은 기다리지 않고 읽는다.
        self.find(self.CONTAINER)
        return self.find_present(self.ITEM)
