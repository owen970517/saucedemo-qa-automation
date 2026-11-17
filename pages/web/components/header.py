"""로그인 후 모든 화면 상단에 공통으로 있는 헤더(메뉴, 장바구니 아이콘).

화면마다 같은 locator를 반복해서 쓰지 않도록 컴포넌트로 분리했다.
로그인 후 화면의 Page Object(AppPage)가 `self.header`로 가지고 있다.
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.reporting import step


class Header(BasePage):
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    MENU_CLOSE_BUTTON = (By.ID, "react-burger-cross-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    RESET_APP_STATE_LINK = (By.ID, "reset_sidebar_link")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")

    # ---------- 동작 ----------

    @step("로그아웃")
    def logout(self):
        """메뉴를 열고 Logout을 눌러 로그인 화면으로 이동한다."""
        # LoginPage → InventoryPage → Header → LoginPage 순환 import를 피하려고 여기서 import한다.
        from pages.web.login_page import LoginPage

        self.click(self.MENU_BUTTON)
        # 메뉴가 옆에서 밀려 나오는 동안은 클릭할 수 없다. click()이 클릭 가능해질 때까지 기다린다.
        self.click(self.LOGOUT_LINK)
        return LoginPage(self.driver).arrived()

    @step("앱 상태 초기화 (Reset App State)")
    def reset_app_state(self) -> None:
        """메뉴의 "Reset App State"를 누르고 메뉴를 닫는다."""
        self.click(self.MENU_BUTTON)
        self.click(self.RESET_APP_STATE_LINK)
        self.click(self.MENU_CLOSE_BUTTON)
        # 메뉴가 완전히 닫힐 때까지 기다린다. 닫히는 중에는 메뉴가 화면을 가려 다음 클릭을 가로챈다.
        self.is_gone(self.MENU_CLOSE_BUTTON)

    @step("장바구니 화면 열기")
    def open_cart(self):
        """장바구니 아이콘을 눌러 장바구니 화면으로 이동한다."""
        from pages.web.cart_page import CartPage

        self.click(self.CART_LINK)
        return CartPage(self.driver).arrived()

    # ---------- 상태 읽기 ----------

    def cart_count(self) -> int:
        """장바구니 아이콘의 배지 숫자. 배지가 없으면(담은 상품이 없으면) 0."""
        # 헤더가 로딩됐는지 먼저 확인한 뒤, 없을 수도 있는 배지는 기다리지 않고 읽는다.
        self.find(self.CART_LINK)
        badges = self.find_present(self.CART_BADGE)
        return int(badges[0].text) if badges else 0
