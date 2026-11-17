# BUG-006: 로그아웃 후 다른 계정으로 로그인하면 이전 사용자의 장바구니가 그대로 보임

| 항목 | 내용 |
|---|---|
| 심각도 | Major (다른 사용자의 장바구니 내용이 노출되고, 의도하지 않은 상품을 결제할 수 있음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `standard_user` → `visual_user` (계정 조합과 무관하게 재현) |
| 관련 TC | TC-CART-011 (`test_cart_is_not_shared_with_other_user`) |
| 재현율 | 100% |

## 재현 절차

1. `standard_user`로 로그인한다.
2. "Sauce Labs Backpack"을 장바구니에 담는다.
3. 메뉴에서 로그아웃한다.
4. 같은 브라우저에서 `visual_user`로 로그인한다.
5. 장바구니 화면을 연다.

## 기대결과

`visual_user`의 장바구니는 비어 있다 (배지 없음).

## 실제결과

배지가 1이고, 장바구니에 `standard_user`가 담은 "Sauce Labs Backpack"이 있다.

## 증거

`visual_user`로 로그인한 직후의 장바구니 화면:

![다른 사용자의 장바구니](images/BUG-006-other-user-cart.png)

## 원인 추정

장바구니가 브라우저 `localStorage`의 `cart-contents` 키에 계정 구분 없이 저장되고, 로그아웃할 때 지워지지 않는다.
(담은 직후 `localStorage` 값: `"cart-contents": "[4]"`)

## 비고

결함용 계정이 아닌 정상 계정에서 재현된다. 공용 PC처럼 한 브라우저를 여러 사람이 쓰는 환경에서 문제가 된다.
같은 계정으로 다시 로그인했을 때 장바구니가 유지되는 것(TC-CART-010)은 정상 동작으로 판단했다.
