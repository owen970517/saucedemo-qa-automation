"""결제 흐름 테스트. TC 문서: docs/test-cases/checkout.md"""
from decimal import ROUND_HALF_UP, Decimal

import pytest

from pages.web.checkout_overview_page import CheckoutOverviewPage
from pages.web.product import parse_price
from tests.helpers import known_bug
from utils.data_loader import load_json

pytestmark = [pytest.mark.web, pytest.mark.regression]

CATALOG = load_json("products.json")
CHECKOUT = load_json("checkout.json")
CUSTOMER = CHECKOUT["customer"]
TAX_RATE = Decimal(CHECKOUT["tax_rate"])

ALL_ITEMS = [item["name"] for item in CATALOG]
TWO_ITEMS = ALL_ITEMS[:2]
ONE_ITEM = ALL_ITEMS[:1]


def _case(tc_id, *values, bug=None):
    """parametrize 케이스 하나 = TC 하나. bug를 주면 알려진 결함(xfail)으로 표시한다."""
    marks = [pytest.mark.tc(tc_id)]
    if bug:
        marks.append(known_bug(bug))
    return pytest.param(*values, id=tc_id, marks=marks)


def _missing_field_cases():
    return [
        _case(c["tc_id"], c["first_name"], c["last_name"], c["postal_code"], c["expected_error"])
        for c in CHECKOUT["missing_field_cases"]
    ]


def _open_cart_with(inventory, names):
    """상품들을 담고 장바구니 화면을 연다. (결제 테스트의 공통 사전조건)"""
    for name in names:
        inventory.add_to_cart(name)
    return inventory.header.open_cart()


def _open_overview_with(inventory, names):
    """상품들을 담고 배송 정보를 입력해 주문 확인 화면까지 간다."""
    info = _open_cart_with(inventory, names).checkout()
    return info.continue_to_overview(**CUSTOMER)


def _expected_tax(subtotal: Decimal) -> Decimal:
    """세금 = 상품 금액 합계 × 세율, 센트 단위에서 반올림."""
    return (subtotal * TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@pytest.mark.smoke
@pytest.mark.parametrize(
    "user_key",
    [
        _case("TC-CHK-001", "standard"),
        _case("TC-CHK-015", "problem", bug="BUG-013-problem-user-last-name-input.md"),
        _case("TC-CHK-016", "error", bug="BUG-014-error-user-finish-not-working.md"),
    ],
)
def test_checkout_completes_order(login_as, user_key):
    # Given: 상품 두 개가 담긴 장바구니 화면에 있다
    cart = _open_cart_with(login_as(user_key), TWO_ITEMS)

    # When: Checkout → 배송 정보 입력 → 주문 확인 → Finish 순서로 진행한다
    info = cart.checkout()
    assert info.is_loaded()
    overview = info.continue_to_overview(**CUSTOMER)
    assert overview.is_loaded()
    complete = overview.finish()

    # Then: 주문 완료 화면이 표시되고 장바구니가 비워진다
    assert complete.is_loaded()
    assert complete.confirmation_text() == "Thank you for your order!"
    assert complete.header.cart_count() == 0


@pytest.mark.tc("TC-CHK-002")
def test_checkout_overview_lists_cart_items(inventory_page):
    # Given: 상품 두 개를 담고, 장바구니 화면의 내용을 기억해 둔다
    cart = _open_cart_with(inventory_page, TWO_ITEMS)
    in_cart = cart.products()

    # When: 배송 정보를 입력해 주문 확인 화면으로 간다
    overview = cart.checkout().continue_to_overview(**CUSTOMER)

    # Then: 주문 확인 화면의 상품이 장바구니와 같고 수량은 각각 1이다
    assert overview.products() == in_cart
    assert overview.quantities() == [1, 1]


@pytest.mark.parametrize(
    "item_names",
    [
        _case("TC-CHK-003", ONE_ITEM),
        _case("TC-CHK-004", ALL_ITEMS),
    ],
)
def test_checkout_overview_totals_are_calculated_correctly(inventory_page, item_names):
    # When: 상품을 담고 주문 확인 화면까지 간다
    overview = _open_overview_with(inventory_page, item_names)

    # Then: 상품 금액 합계 = 표시된 상품 가격의 합
    expected_subtotal = sum(parse_price(p.price) for p in overview.products())
    assert overview.subtotal() == expected_subtotal
    # And: 세금 = 합계 × 세율 (센트 단위 반올림)
    assert overview.tax() == _expected_tax(expected_subtotal)
    # And: 최종 금액 = 합계 + 세금
    assert overview.total() == overview.subtotal() + overview.tax()


@pytest.mark.negative
@pytest.mark.parametrize("first_name, last_name, postal_code, expected_error", _missing_field_cases())
def test_checkout_info_with_missing_field_shows_error(
    inventory_page, first_name, last_name, postal_code, expected_error
):
    # Given: 배송 정보 입력 화면에 있다
    info = _open_cart_with(inventory_page, ONE_ITEM).checkout()

    # When: 필수값을 빠뜨리고 Continue를 누른다
    info.continue_expecting_failure(first_name, last_name, postal_code)

    # Then: 필수값 오류가 표시되고 다음 단계로 넘어가지 않는다
    assert info.error_message() == expected_error
    assert info.PATH in info.current_url


@pytest.mark.negative
@pytest.mark.tc("TC-CHK-009")
@known_bug("BUG-012-checkout-accepts-whitespace-only.md")
def test_checkout_info_with_whitespace_only_is_rejected(inventory_page):
    # Given: 배송 정보 입력 화면에 있다
    info = _open_cart_with(inventory_page, ONE_ITEM).checkout()

    # When: 모든 입력란에 공백만 넣고 Continue를 누른다
    info.continue_expecting_failure(" ", " ", " ")

    # Then: 다음 단계로 넘어가지 않는다
    assert info.PATH in info.current_url


@pytest.mark.tc("TC-CHK-010")
def test_checkout_info_cancel_returns_to_cart(inventory_page):
    # Given: 배송 정보 입력 화면에 있다
    info = _open_cart_with(inventory_page, TWO_ITEMS).checkout()

    # When: Cancel을 누른다
    cart = info.cancel()

    # Then: 장바구니 화면으로 돌아가고 담은 상품은 그대로다
    assert cart.is_loaded()
    assert [p.name for p in cart.products()] == TWO_ITEMS


@pytest.mark.tc("TC-CHK-011")
def test_checkout_overview_cancel_returns_to_inventory(inventory_page):
    # Given: 주문 확인 화면에 있다
    overview = _open_overview_with(inventory_page, TWO_ITEMS)

    # When: Cancel을 누른다
    inventory = overview.cancel()

    # Then: 상품 목록으로 돌아가고 장바구니는 그대로다 (주문되지 않음)
    assert inventory.is_loaded()
    assert inventory.header.cart_count() == len(TWO_ITEMS)


@pytest.mark.tc("TC-CHK-012")
def test_checkout_complete_back_home_returns_to_inventory(inventory_page):
    # Given: 주문을 완료했다
    complete = _open_overview_with(inventory_page, ONE_ITEM).finish()
    assert complete.is_loaded()

    # When: Back Home을 누른다
    inventory = complete.back_home()

    # Then: 상품 목록으로 돌아가고, 주문한 상품은 다시 담을 수 있는 상태다
    assert inventory.is_loaded()
    assert inventory.header.cart_count() == 0
    assert not inventory.is_in_cart(ONE_ITEM[0])


@pytest.mark.negative
@pytest.mark.tc("TC-CHK-013")
@known_bug("BUG-010-checkout-with-empty-cart.md")
def test_checkout_with_empty_cart_is_blocked(inventory_page):
    # Given: 빈 장바구니 화면에 있다
    cart = inventory_page.header.open_cart()
    assert cart.products() == []

    # When: Checkout을 누른다
    cart.checkout()

    # Then: 결제 단계로 넘어가지 않고 장바구니 화면에 머문다
    assert cart.PATH in cart.current_url


@pytest.mark.negative
@pytest.mark.tc("TC-CHK-014")
@known_bug("BUG-011-checkout-step-one-can-be-skipped.md")
def test_checkout_overview_without_customer_info_is_blocked(inventory_page, driver):
    # Given: 상품을 담았지만 배송 정보는 입력하지 않았다
    _open_cart_with(inventory_page, ONE_ITEM)

    # When: 주문 확인 화면의 URL로 직접 이동한다
    overview = CheckoutOverviewPage(driver).open()

    # Then: 주문 확인 화면이 열리지 않는다 (배송 정보 입력 단계를 건너뛸 수 없다)
    assert overview.PATH not in overview.current_url
