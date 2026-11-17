"""상품 목록·정렬·상세 테스트. TC 문서: docs/test-cases/inventory.md"""
import pytest
from selenium.common.exceptions import UnexpectedAlertPresentException

from pages.web.inventory_page import InventoryPage
from pages.web.item_detail_page import ItemDetailPage
from pages.web.product import parse_price
from tests.helpers import known_bug
from utils.data_loader import load_json

pytestmark = [pytest.mark.web, pytest.mark.regression]

CATALOG = load_json("products.json")

# 정렬 옵션별 (비교할 값을 꺼내는 함수, 내림차순 여부)
SORT_RULES = {
    InventoryPage.SORT_NAME_ASC: (lambda p: p.name, False),
    InventoryPage.SORT_NAME_DESC: (lambda p: p.name, True),
    InventoryPage.SORT_PRICE_ASC: (lambda p: parse_price(p.price), False),
    InventoryPage.SORT_PRICE_DESC: (lambda p: parse_price(p.price), True),
}


def _case(tc_id, *values, bug=None, raises=AssertionError):
    """parametrize 케이스 하나 = TC 하나. bug를 주면 알려진 결함(xfail)으로 표시한다."""
    marks = [pytest.mark.tc(tc_id)]
    if bug:
        marks.append(known_bug(bug, raises=raises))
    return pytest.param(*values, id=tc_id, marks=marks)


@pytest.mark.smoke
@pytest.mark.tc("TC-INV-001")
def test_inventory_shows_all_catalog_products(inventory_page):
    # When: 상품 목록을 읽는다
    products = inventory_page.products()

    # Then: 기준 데이터의 상품이 이름·가격이 일치하게 모두 표시된다
    shown = sorted((p.name, p.price) for p in products)
    expected = sorted((item["name"], item["price"]) for item in CATALOG)
    assert shown == expected
    # And: 모든 상품에 설명과 이미지가 있다
    assert all(p.description for p in products)
    assert all(p.image for p in products)


@pytest.mark.tc("TC-INV-002")
def test_inventory_default_sort_is_name_ascending(inventory_page):
    # When: 정렬을 바꾸지 않고 목록을 읽는다
    names = [p.name for p in inventory_page.products()]

    # Then: 이름 오름차순이고 정렬 표시가 "Name (A to Z)"다
    assert names == sorted(names)
    assert inventory_page.current_sort_label() == "Name (A to Z)"


@pytest.mark.parametrize(
    "user_key, option",
    [
        _case("TC-INV-003", "standard", InventoryPage.SORT_NAME_DESC),
        _case("TC-INV-004", "standard", InventoryPage.SORT_PRICE_ASC),
        _case("TC-INV-005", "standard", InventoryPage.SORT_PRICE_DESC),
        _case("TC-INV-012", "problem", InventoryPage.SORT_NAME_DESC,
              bug="BUG-001-problem-user-sort-not-applied.md"),
        _case("TC-INV-015", "error", InventoryPage.SORT_NAME_DESC,
              bug="BUG-004-error-user-sort-alert.md",
              # 이 결함은 검증 실패가 아니라 오류 알림창으로 나타난다.
              raises=UnexpectedAlertPresentException),
    ],
)
def test_inventory_sort_orders_products(login_as, user_key, option):
    # Given: 로그인해서 정렬 전 목록을 기억해 둔다
    inventory = login_as(user_key)
    before = inventory.products()
    key, descending = SORT_RULES[option]

    # When: 정렬 옵션을 선택한다
    inventory.sort_by(option)
    after = inventory.products()

    # Then: 정렬 전 목록을 직접 정렬한 값과 화면 순서가 같다
    assert [key(p) for p in after] == sorted((key(p) for p in before), reverse=descending)
    # And: 상품 구성은 그대로다 (빠지거나 중복된 상품이 없다)
    assert sorted(p.name for p in after) == sorted(p.name for p in before)


@pytest.mark.tc("TC-INV-006")
def test_inventory_sort_back_to_name_ascending(inventory_page):
    # Given: 다른 정렬(가격 내림차순)이 적용되어 있다
    inventory_page.sort_by(InventoryPage.SORT_PRICE_DESC)

    # When: 이름 오름차순을 다시 선택한다
    inventory_page.sort_by(InventoryPage.SORT_NAME_ASC)

    # Then: 이름 오름차순으로 돌아온다
    names = [p.name for p in inventory_page.products()]
    assert names == sorted(names)
    assert inventory_page.current_sort_label() == "Name (A to Z)"


@pytest.mark.parametrize(
    "user_key",
    [
        _case("TC-INV-007", "standard"),
        _case("TC-INV-014", "problem", bug="BUG-003-problem-user-wrong-detail.md"),
        _case("TC-INV-016", "visual", bug="BUG-005-visual-user-price-mismatch.md"),
    ],
)
def test_item_detail_matches_inventory_item(login_as, user_key):
    # Given: 목록에서 첫 번째 상품의 정보를 기억해 둔다
    inventory = login_as(user_key)
    listed = inventory.products()[0]

    # When: 그 상품의 이름을 클릭한다
    detail = inventory.open_item_by_name(listed.name)

    # Then: 상세 화면의 이름·설명·가격이 목록에서 본 값과 같다
    assert detail.is_loaded()
    shown = detail.product()
    assert shown.name == listed.name
    assert shown.description == listed.description
    assert shown.price == listed.price


@pytest.mark.tc("TC-INV-008")
def test_item_image_click_opens_same_item_detail(inventory_page):
    # Given: 목록의 첫 번째 상품
    listed = inventory_page.products()[0]

    # When: 그 상품의 이미지를 클릭한다
    detail = inventory_page.open_item_by_image(listed.name)

    # Then: 같은 상품의 상세 화면이 열린다
    assert detail.is_loaded()
    assert detail.product_name() == listed.name


@pytest.mark.tc("TC-INV-009")
def test_item_detail_back_button_returns_to_inventory(inventory_page):
    # Given: 상품 상세 화면에 있다
    first_name = inventory_page.products()[0].name
    detail = inventory_page.open_item_by_name(first_name)
    assert detail.is_loaded()

    # When: "Back to products"를 누른다
    inventory = detail.back_to_products()

    # Then: 상품 목록 화면으로 돌아온다
    assert inventory.is_loaded()


@pytest.mark.negative
@pytest.mark.tc("TC-INV-010")
def test_item_detail_with_unknown_id_shows_not_found(inventory_page, driver):
    # Given: 로그인한 상태다 (inventory_page fixture)

    # When: 존재하지 않는 상품 id의 상세 URL로 직접 이동한다
    detail = ItemDetailPage(driver).open_with_id(999)

    # Then: 상품을 찾을 수 없다는 안내가 표시된다
    assert detail.product_name() == "ITEM NOT FOUND"


@pytest.mark.parametrize(
    "user_key",
    [
        _case("TC-INV-011", "standard"),
        _case("TC-INV-013", "problem", bug="BUG-002-problem-user-same-image.md"),
    ],
)
def test_inventory_items_have_distinct_images(login_as, user_key):
    # When: 로그인해서 상품 이미지 주소를 읽는다
    images = [p.image for p in login_as(user_key).products()]

    # Then: 상품마다 이미지가 다르다
    assert len(set(images)) == len(images)
