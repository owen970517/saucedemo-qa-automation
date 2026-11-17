# BUG-007: "Reset App State" 후 장바구니는 비워지지만 상품 버튼이 "Remove"로 남음

| 항목 | 내용 |
|---|---|
| 심각도 | Minor (화면 표시와 실제 상태가 다름. 새로고침하면 해소됨) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `standard_user` |
| 관련 TC | TC-CART-012 (`test_reset_app_state_clears_cart_and_buttons`) |
| 재현율 | 100% |

## 재현 절차

1. `standard_user`로 로그인한다.
2. 상품 목록에서 "Sauce Labs Backpack"의 "Add to cart"를 누른다. (배지 1, 버튼 "Remove")
3. 왼쪽 위 메뉴를 열고 "Reset App State"를 누른다.
4. 메뉴를 닫고 상품 목록을 확인한다.

## 기대결과

- 장바구니 배지가 사라진다.
- "Sauce Labs Backpack"의 버튼이 "Add to cart"로 돌아온다.

## 실제결과

- 장바구니 배지는 사라진다. (정상)
- 버튼은 "Remove"로 남아 있다. 장바구니는 비었는데 상품이 담긴 것처럼 보인다.
- 새로고침하면 버튼이 "Add to cart"로 돌아온다.

## 증거

배지는 없는데 첫 번째 상품의 버튼이 "Remove"인 화면:

![초기화 후 Remove 버튼](images/BUG-007-remove-button-after-reset.png)

## 비고

결함용 계정이 아닌 정상 계정에서 재현된다. 저장된 상태는 초기화되지만 화면이 다시 그려지지 않는 것으로 보인다.
