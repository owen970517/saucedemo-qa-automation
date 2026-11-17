# BUG-008: `problem_user`, `error_user` 계정에서 일부 상품이 장바구니에 담기지 않음

| 항목 | 내용 |
|---|---|
| 심각도 | Critical (상품 절반을 구매할 수 없음, 우회 방법 없음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `problem_user`, `error_user` (증상 동일) |
| 관련 TC | TC-CART-013, TC-CART-015 (`test_add_all_items_fills_cart`) |
| 재현율 | 100% |

## 재현 절차

1. `problem_user`로 로그인한다.
2. 상품 목록에서 6개 상품의 "Add to cart"를 차례로 누른다.

## 기대결과

6개 상품이 모두 담기고 배지가 6이 된다.

## 실제결과

3개만 담기고 배지는 3이다. 나머지 3개는 버튼을 눌러도 반응이 없다(버튼이 "Add to cart"에 머묾).

| 상품 | 결과 |
|---|---|
| Sauce Labs Backpack | 담김 |
| Sauce Labs Bike Light | 담김 |
| Sauce Labs Bolt T-Shirt | **담기지 않음** |
| Sauce Labs Fleece Jacket | **담기지 않음** |
| Sauce Labs Onesie | 담김 |
| Test.allTheThings() T-Shirt (Red) | **담기지 않음** |

## 증거

6개를 모두 누른 뒤의 화면 (배지 3):

![일부 상품 미담김](images/BUG-008-items-not-added.png)

## 비고

`standard_user`에서는 6개가 모두 담긴다 (TC-CART-003). 오류 메시지가 표시되지 않아 사용자는 실패 이유를 알 수 없다.
