"""장바구니 테스트. TC 문서: docs/test-cases/cart.md"""
import pytest

from config.settings import settings
from tests.helpers import known_bug
from utils.data_loader import load_json

pytestmark = [pytest.mark.web, pytest.mark.regression]

CATALOG = load_json("products.json")
ITEM_A = CATALOG[0]["name"]
ITEM_B = CATALOG[1]["name"]


def _case(tc_id, *values, bug=None):
    """parametrize 케이스 하나 = TC 하나. bug를 주면 알려진 결함(xfail)으로 표시한다."""
    marks = [pytest.mark.tc(tc_id)]
    if bug:
        marks.append(known_bug(bug))
    return pytest.param(*values, id=tc_id, marks=marks)


@pytest.mark.tc("TC-CART-001")
def test_cart_is_empty_initially(inventory_page):
    # Given: 방금 로그인해서 아무것도 담지 않았다

    # Then: 배지가 없고
    assert inventory_page.header.cart_count() == 0

    # When: 장바구니 화면을 열면
    cart = inventory_page.header.open_cart()

    # Then: 담긴 상품이 없다
    assert cart.is_loaded()
    assert cart.products() == []


@pytest.mark.smoke
@pytest.mark.tc("TC-CART-002")
def test_add_item_shows_badge_and_remove_button(inventory_page):
    # When: 상품 하나를 담는다
    inventory_page.add_to_cart(ITEM_A)

    # Then: 배지가 1이 되고 그 상품의 버튼이 "Remove" 상태가 된다
    assert inventory_page.header.cart_count() == 1
    assert inventory_page.is_in_cart(ITEM_A)


@pytest.mark.parametrize(
    "user_key",
    [
        _case("TC-CART-003", "standard"),
        _case("TC-CART-013", "problem", bug="BUG-008-some-items-cannot-be-added.md"),
        _case("TC-CART-015", "error", bug="BUG-008-some-items-cannot-be-added.md"),
    ],
)
def test_add_all_items_fills_cart(login_as, user_key):
    # Given: 로그인한 상태다
    inventory = login_as(user_key)

    # When: 목록의 모든 상품을 담는다
    names = inventory.add_all_to_cart()

    # Then: 배지가 전체 상품 수와 같고
    assert inventory.header.cart_count() == len(names)
    # And: 장바구니 화면에 모든 상품이 있다
    cart = inventory.header.open_cart()
    assert sorted(p.name for p in cart.products()) == sorted(names)


@pytest.mark.parametrize(
    "user_key",
    [
        _case("TC-CART-004", "standard"),
        _case("TC-CART-014", "problem", bug="BUG-009-item-cannot-be-removed.md"),
        _case("TC-CART-016", "error", bug="BUG-009-item-cannot-be-removed.md"),
    ],
)
def test_remove_item_on_inventory_empties_cart(login_as, user_key):
    # Given: 상품 하나가 담겨 있다
    inventory = login_as(user_key)
    inventory.add_to_cart(ITEM_A)
    assert inventory.header.cart_count() == 1

    # When: 목록에서 그 상품의 "Remove"를 누른다
    inventory.remove_from_cart(ITEM_A)

    # Then: 배지가 사라지고 버튼이 "Add to cart" 상태로 돌아온다
    assert inventory.header.cart_count() == 0
    assert not inventory.is_in_cart(ITEM_A)


@pytest.mark.smoke
@pytest.mark.tc("TC-CART-005")
def test_cart_page_lists_added_items(inventory_page):
    # Given: 상품 두 개를 담고, 목록에 표시된 정보를 기억해 둔다
    listed = {p.name: p for p in inventory_page.products()}
    inventory_page.add_to_cart(ITEM_A)
    inventory_page.add_to_cart(ITEM_B)

    # When: 장바구니 화면을 연다
    cart = inventory_page.header.open_cart()

    # Then: 담은 상품의 이름·설명·가격이 목록과 같고 수량은 각각 1이다
    in_cart = cart.products()
    assert [p.name for p in in_cart] == [ITEM_A, ITEM_B]
    for product in in_cart:
        assert product.description == listed[product.name].description
        assert product.price == listed[product.name].price
    assert cart.quantities() == [1, 1]


@pytest.mark.tc("TC-CART-006")
def test_remove_item_on_cart_page_keeps_other_items(inventory_page):
    # Given: 상품 두 개를 담고 장바구니 화면에 있다
    inventory_page.add_to_cart(ITEM_A)
    inventory_page.add_to_cart(ITEM_B)
    cart = inventory_page.header.open_cart()

    # When: 그중 하나를 뺀다
    cart.remove_item(ITEM_A)

    # Then: 나머지 상품만 남고 배지가 1이 된다
    assert [p.name for p in cart.products()] == [ITEM_B]
    assert cart.header.cart_count() == 1


@pytest.mark.tc("TC-CART-007")
def test_continue_shopping_keeps_cart(inventory_page):
    # Given: 상품을 담고 장바구니 화면에 있다
    inventory_page.add_to_cart(ITEM_A)
    cart = inventory_page.header.open_cart()

    # When: "Continue Shopping"을 누른다
    inventory = cart.continue_shopping()

    # Then: 상품 목록으로 돌아가고 장바구니는 그대로다
    assert inventory.is_loaded()
    assert inventory.header.cart_count() == 1
    assert inventory.is_in_cart(ITEM_A)


@pytest.mark.tc("TC-CART-008")
def test_add_item_from_detail_page(inventory_page):
    # Given: 상품 상세 화면에 있다
    detail = inventory_page.open_item_by_name(ITEM_A)

    # When: 상세 화면에서 상품을 담는다
    detail.add_to_cart()

    # Then: 배지가 1이 되고 장바구니에 그 상품이 있다
    assert detail.header.cart_count() == 1
    cart = detail.header.open_cart()
    assert [p.name for p in cart.products()] == [ITEM_A]


@pytest.mark.tc("TC-CART-009")
def test_cart_persists_after_refresh(inventory_page):
    # Given: 상품을 담았다
    inventory_page.add_to_cart(ITEM_A)

    # When: 새로고침한다
    inventory_page.refresh()

    # Then: 장바구니가 유지된다
    assert inventory_page.header.cart_count() == 1
    assert inventory_page.is_in_cart(ITEM_A)


@pytest.mark.tc("TC-CART-010")
def test_cart_persists_after_relogin_as_same_user(inventory_page, users):
    # Given: 상품을 담았다
    inventory_page.add_to_cart(ITEM_A)

    # When: 로그아웃했다가 같은 계정으로 다시 로그인한다
    login_page = inventory_page.header.logout()
    inventory = login_page.login(users["standard"], settings.valid_password)

    # Then: 장바구니가 유지된다
    assert inventory.header.cart_count() == 1
    assert inventory.is_in_cart(ITEM_A)


@pytest.mark.negative
@pytest.mark.tc("TC-CART-011")
@known_bug("BUG-006-cart-shared-between-users.md")
def test_cart_is_not_shared_with_other_user(inventory_page, users):
    # Given: 정상 계정으로 상품을 담았다
    inventory_page.add_to_cart(ITEM_A)

    # When: 로그아웃하고 다른 계정으로 로그인한다
    login_page = inventory_page.header.logout()
    other_inventory = login_page.login(users["visual"], settings.valid_password)

    # Then: 이전 사용자의 장바구니가 보이지 않는다
    assert other_inventory.is_loaded()
    assert other_inventory.header.cart_count() == 0


@pytest.mark.tc("TC-CART-012")
@known_bug("BUG-007-reset-app-state-keeps-remove-button.md")
def test_reset_app_state_clears_cart_and_buttons(inventory_page):
    # Given: 상품을 담았다
    inventory_page.add_to_cart(ITEM_A)

    # When: 메뉴에서 "Reset App State"를 누른다
    inventory_page.header.reset_app_state()

    # Then: 배지가 사라지고 버튼도 "Add to cart" 상태로 돌아온다
    assert inventory_page.header.cart_count() == 0
    assert not inventory_page.is_in_cart(ITEM_A)
