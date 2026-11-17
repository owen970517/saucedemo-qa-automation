"""로그인 후 모든 화면 상단에 공통으로 있는 헤더(메뉴, 장바구니 아이콘).

화면마다 같은 locator를 반복해서 쓰지 않도록 컴포넌트로 분리했다.
각 Page Object가 `self.header`로 가지고 있다.
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class Header(BasePage):
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")

    def logout(self):
        """메뉴를 열고 Logout을 눌러 로그인 화면으로 이동한다."""
        # LoginPage → InventoryPage → Header → LoginPage 순환 import를 피하려고 여기서 import한다.
        from pages.web.login_page import LoginPage

        self.click(self.MENU_BUTTON)
        # 메뉴가 옆에서 밀려 나오는 동안은 클릭할 수 없다. click()이 클릭 가능해질 때까지 기다린다.
        self.click(self.LOGOUT_LINK)
        return LoginPage(self.driver)
