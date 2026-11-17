"""상품 상세 화면."""
from selenium.webdriver.common.by import By

from config.settings import settings
from pages.web.product import Product
from pages.web.web_page import WebPage


class ItemDetailPage(WebPage):
    PATH = "/inventory-item.html"

    BACK_BUTTON = (By.ID, "back-to-products")
    NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    DESC = (By.CSS_SELECTOR, "[data-test='inventory-item-desc']")
    PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    IMAGE = (By.CSS_SELECTOR, "[data-test='inventory-item'] img")

    # ---------- 동작 ----------

    def open_with_id(self, item_id: int) -> "ItemDetailPage":
        """상품 id를 지정해 상세 화면 URL로 직접 이동한다. (로그인 상태여야 한다)"""
        url = f"{settings.base_url}{self.PATH}?id={item_id}"
        self.logger.info("open: %s", url)
        self.driver.get(url)
        return self

    def back_to_products(self):
        # InventoryPage ↔ ItemDetailPage 순환 import를 피하려고 여기서 import한다.
        from pages.web.inventory_page import InventoryPage

        self.click(self.BACK_BUTTON)
        return InventoryPage(self.driver)

    # ---------- 상태 읽기 ----------

    def is_loaded(self) -> bool:
        return self.is_visible(self.BACK_BUTTON) and self.PATH in self.current_url

    def product_name(self) -> str:
        return self.text_of(self.NAME)

    def product(self) -> Product:
        return Product(
            name=self.text_of(self.NAME),
            description=self.text_of(self.DESC),
            price=self.text_of(self.PRICE),
            image=self.find(self.IMAGE).get_attribute("src"),
        )
