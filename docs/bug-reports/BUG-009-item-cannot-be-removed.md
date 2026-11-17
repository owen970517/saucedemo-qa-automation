# BUG-009: `problem_user`, `error_user` 계정에서 상품 목록의 "Remove"가 동작하지 않음

| 항목 | 내용 |
|---|---|
| 심각도 | Major (기능이 동작하지 않지만 장바구니 화면에서 빼는 우회 방법이 있음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `problem_user`, `error_user` (증상 동일) |
| 관련 TC | TC-CART-014, TC-CART-016 (`test_remove_item_on_inventory_empties_cart`) |
| 재현율 | 100% |

## 재현 절차

1. `problem_user`로 로그인한다.
2. 상품 목록에서 "Sauce Labs Backpack"의 "Add to cart"를 누른다. (배지 1, 버튼 "Remove")
3. 같은 상품의 "Remove"를 누른다.

## 기대결과

배지가 사라지고 버튼이 "Add to cart"로 돌아온다.

## 실제결과

배지가 1 그대로이고 버튼도 "Remove"에 머문다. 여러 번 눌러도 같다.

## 우회 방법

장바구니 화면(`/cart.html`)의 "Remove" 버튼은 정상 동작한다.

## 증거

자동화 테스트 실행 결과: "Remove" 클릭 후에도 배지 값이 1이고 버튼 상태가 "Remove"로 읽힌다.

```
assert inventory.header.cart_count() == 0   →  실제 값 1
```

## 비고

`standard_user`에서는 같은 절차가 정상 동작한다 (TC-CART-004).
