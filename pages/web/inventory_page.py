"""상품 목록 화면. (3단계에서는 로그인 성공 확인에 필요한 부분만 구현)"""
from selenium.webdriver.common.by import By

from pages.web.components.header import Header
from pages.web.web_page import WebPage


class InventoryPage(WebPage):
    PATH = "/inventory.html"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")

    def __init__(self, driver):
        super().__init__(driver)
        # 메뉴·장바구니 아이콘은 로그인 후 모든 화면에 공통이라 별도 컴포넌트로 분리했다.
        self.header = Header(driver)

    def is_loaded(self) -> bool:
        """화면 제목이 보이고 URL이 상품 목록 경로이면 True."""
        return self.is_visible(self.TITLE) and self.PATH in self.current_url

    def title_text(self) -> str:
        return self.text_of(self.TITLE)
