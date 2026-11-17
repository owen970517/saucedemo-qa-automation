"""웹 테스트 공통 fixture."""
import pytest

from config.settings import settings
from pages.web.inventory_page import InventoryPage
from pages.web.login_page import LoginPage
from utils.data_loader import load_json


@pytest.fixture(scope="session")
def users() -> dict:
    """계정 유형별 아이디. 예: users["standard"]"""
    return load_json("users.json")


@pytest.fixture
def login_page(driver) -> LoginPage:
    """로그인 화면을 연 상태."""
    return LoginPage(driver).open()


@pytest.fixture
def inventory_page(login_page, users) -> InventoryPage:
    """정상 계정으로 로그인해 상품 목록 화면에 있는 상태.

    로그인이 사전조건인 테스트는 이 fixture로 상태를 만든다.
    다른 테스트가 남긴 로그인 상태에 의존하지 않기 위해서다.
    """
    return login_page.login(users["standard"], settings.valid_password)
