"""상품 목록 화면."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.web.item_detail_page import ItemDetailPage
from pages.web.product import Product
from pages.web.web_page import AppPage
from utils.reporting import step


class InventoryPage(AppPage):
    PATH = "/inventory.html"

    # 정렬 옵션 (드롭다운 option의 value)
    SORT_NAME_ASC = "az"
    SORT_NAME_DESC = "za"
    SORT_PRICE_ASC = "lohi"
    SORT_PRICE_DESC = "hilo"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    SORT_SELECT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    ACTIVE_SORT_LABEL = (By.CSS_SELECTOR, "[data-test='active-option']")
    ITEM = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    # 아래 4개는 ITEM(상품 카드) 안에서 찾는다.
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_DESC = (By.CSS_SELECTOR, "[data-test='inventory-item-desc']")
    ITEM_PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    ITEM_IMAGE = (By.CSS_SELECTOR, "img")

    # 상품 이름으로 특정 상품을 골라야 해서 텍스트 기반 XPath를 쓴다.
    # (id와 data-test에는 상품 이름이 아닌 내부 번호가 들어 있어 이름으로 찾을 수 없다.)
    ITEM_NAME_BY_TEXT = "//*[@data-test='inventory-item-name'][normalize-space()='{name}']"
    ITEM_IMAGE_BY_NAME = (
        "//*[@data-test='inventory-item']"
        "[.//*[@data-test='inventory-item-name'][normalize-space()='{name}']]//img"
    )
    # 담기 전에는 data-test가 "add-to-cart-...", 담은 뒤에는 "remove-..."인 버튼 하나가 있다.
    ITEM_BUTTON_BY_NAME = (
        "//*[@data-test='inventory-item']"
        "[.//*[@data-test='inventory-item-name'][normalize-space()='{name}']]"
        "//button[starts-with(@data-test, '{action}')]"
    )
    ADD_ACTION = "add-to-cart"
    REMOVE_ACTION = "remove"

    # ---------- 동작 ----------

    @step("정렬 선택: {option}")
    def sort_by(self, option: str) -> None:
        """정렬 옵션을 선택한다. option은 SORT_* 상수."""
        self.logger.info("sort by: %s", option)
        Select(self.find(self.SORT_SELECT)).select_by_value(option)

    @step("상품 이름 클릭: {name}")
    def open_item_by_name(self, name: str) -> ItemDetailPage:
        """상품 이름을 클릭해 상세 화면으로 이동한다."""
        self.click((By.XPATH, self.ITEM_NAME_BY_TEXT.format(name=name)))
        return ItemDetailPage(self.driver).arrived()

    @step("상품 이미지 클릭: {name}")
    def open_item_by_image(self, name: str) -> ItemDetailPage:
        """상품 이미지를 클릭해 상세 화면으로 이동한다."""
        self.click((By.XPATH, self.ITEM_IMAGE_BY_NAME.format(name=name)))
        return ItemDetailPage(self.driver).arrived()

    @step("상품 담기: {name}")
    def add_to_cart(self, name: str) -> None:
        """상품의 "Add to cart" 버튼을 누른다."""
        self.click(self._item_button(name, self.ADD_ACTION))

    @step("상품 빼기: {name}")
    def remove_from_cart(self, name: str) -> None:
        """상품의 "Remove" 버튼을 누른다."""
        self.click(self._item_button(name, self.REMOVE_ACTION))

    def add_all_to_cart(self) -> list[str]:
        """목록의 모든 상품을 담고, 담으려고 한 상품 이름을 반환한다."""
        names = [p.name for p in self.products()]
        for name in names:
            self.add_to_cart(name)
        return names

    def _item_button(self, name: str, action: str):
        return (By.XPATH, self.ITEM_BUTTON_BY_NAME.format(name=name, action=action))

    # ---------- 상태 읽기 ----------

    def is_in_cart(self, name: str) -> bool:
        """상품의 버튼이 "Remove" 상태(= 담긴 상태)이면 True."""
        self.find(self.ITEM)  # 목록 로딩 확인
        return bool(self.find_present(self._item_button(name, self.REMOVE_ACTION)))

    def is_loaded(self) -> bool:
        """화면 제목이 보이고 URL이 상품 목록 경로이면 True."""
        return self.is_visible(self.TITLE) and self.PATH in self.current_url

    def title_text(self) -> str:
        return self.text_of(self.TITLE)

    def products(self) -> list[Product]:
        """화면에 표시된 순서대로 상품 정보를 반환한다."""
        return [
            Product(
                name=card.find_element(*self.ITEM_NAME).text,
                description=card.find_element(*self.ITEM_DESC).text,
                price=card.find_element(*self.ITEM_PRICE).text,
                image=card.find_element(*self.ITEM_IMAGE).get_attribute("src"),
            )
            for card in self.find_all(self.ITEM)
        ]

    def current_sort_label(self) -> str:
        """정렬 드롭다운에 표시된 현재 옵션 이름. 예: "Name (A to Z)" """
        return self.text_of(self.ACTIVE_SORT_LABEL)
