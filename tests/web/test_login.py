"""로그인 테스트. TC 문서: docs/test-cases/login.md"""
import pytest

from config.settings import settings
from pages.web.inventory_page import InventoryPage
from pages.web.login_page import LoginPage
from utils.data_loader import load_json

pytestmark = [pytest.mark.web, pytest.mark.regression]

ACCESS_DENIED_ERROR = (
    f"Epic sadface: You can only access '{InventoryPage.PATH}' when you are logged in."
)


def _invalid_login_cases():
    """testdata/login.json의 부정 케이스를 parametrize 인자로 바꾼다.

    케이스 하나가 TC 하나이므로, 테스트 ID와 tc marker에 TC ID를 넣는다.
    """
    params = []
    for case in load_json("login.json")["invalid_cases"]:
        password = settings.valid_password if case["password"] == "<valid>" else case["password"]
        params.append(
            pytest.param(
                case["username"],
                password,
                case["expected_error"],
                id=case["tc_id"],
                marks=pytest.mark.tc(case["tc_id"]),
            )
        )
    return params


@pytest.mark.smoke
@pytest.mark.tc("TC-LOGIN-001")
def test_login_with_valid_user_opens_inventory(login_page, users):
    # When: 정상 계정으로 로그인한다
    inventory = login_page.login(users["standard"], settings.valid_password)

    # Then: 상품 목록 화면으로 이동한다
    assert inventory.is_loaded()
    assert inventory.title_text() == "Products"


@pytest.mark.negative
@pytest.mark.parametrize("username, password, expected_error", _invalid_login_cases())
def test_login_with_invalid_credentials_shows_error(login_page, username, password, expected_error):
    # When: 유효하지 않은 계정 정보로 로그인을 시도한다
    login_page.login_expecting_failure(username, password)

    # Then: 오류 메시지가 표시되고 로그인 화면에 머문다
    assert login_page.error_message() == expected_error
    assert InventoryPage.PATH not in login_page.current_url


@pytest.mark.tc("TC-LOGIN-009")
def test_login_error_close_button_hides_error(login_page):
    # Given: 빈 값으로 로그인을 시도해 오류 메시지가 떠 있다
    login_page.login_expecting_failure("", "")
    assert login_page.error_message() != ""

    # When: 오류 메시지의 닫기 버튼을 누른다
    login_page.close_error()

    # Then: 오류 메시지가 사라진다
    assert login_page.is_error_gone()


@pytest.mark.tc("TC-LOGIN-010")
def test_login_with_enter_key_opens_inventory(login_page, users):
    # When: 계정 정보를 입력하고 Enter 키로 제출한다
    inventory = login_page.login_with_enter_key(users["standard"], settings.valid_password)

    # Then: 상품 목록 화면으로 이동한다
    assert inventory.is_loaded()


@pytest.mark.smoke
@pytest.mark.tc("TC-LOGIN-011")
def test_logout_returns_to_login_page(inventory_page):
    # Given: 로그인한 상태다 (inventory_page fixture)

    # When: 메뉴에서 로그아웃한다
    login_page = inventory_page.header.logout()

    # Then: 로그인 화면으로 돌아가고 입력란이 비어 있다
    assert login_page.is_loaded()
    assert InventoryPage.PATH not in login_page.current_url
    assert login_page.username_value() == ""


@pytest.mark.negative
@pytest.mark.tc("TC-LOGIN-012")
def test_inventory_without_login_redirects_to_login(driver):
    # Given: 로그인하지 않은 새 브라우저다

    # When: 상품 목록 URL로 직접 이동한다
    InventoryPage(driver).open()

    # Then: 로그인 화면으로 보내지고 접근 불가 오류가 표시된다
    login_page = LoginPage(driver)
    assert login_page.is_loaded()
    assert login_page.error_message() == ACCESS_DENIED_ERROR


@pytest.mark.negative
@pytest.mark.tc("TC-LOGIN-013")
def test_back_after_logout_does_not_show_inventory(inventory_page):
    # Given: 로그인했다가 로그아웃한 상태다
    login_page = inventory_page.header.logout()
    assert login_page.is_loaded()

    # When: 브라우저 뒤로가기를 누른다
    login_page.go_back()

    # Then: 상품 목록이 아니라 로그인 화면과 접근 불가 오류가 표시된다
    assert login_page.is_loaded()
    assert login_page.error_message() == ACCESS_DENIED_ERROR


@pytest.mark.tc("TC-LOGIN-014")
def test_login_with_slow_user_opens_inventory_within_timeout(login_page, users):
    # When: 응답이 느린 계정으로 로그인한다
    inventory = login_page.login(users["performance_glitch"], settings.valid_password)

    # Then: 명시적 대기 시간 안에 상품 목록 화면이 표시된다
    assert inventory.is_loaded()
