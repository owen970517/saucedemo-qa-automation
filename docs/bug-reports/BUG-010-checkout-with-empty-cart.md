# BUG-010: 빈 장바구니로 결제를 진행해 $0 주문을 완료할 수 있음

| 항목 | 내용 |
|---|---|
| 심각도 | Major (상품이 없는 주문이 생성됨) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `standard_user` |
| 관련 TC | TC-CHK-013 (`test_checkout_with_empty_cart_is_blocked`) |
| 재현율 | 100% |

## 재현 절차

1. `standard_user`로 로그인한다.
2. 아무것도 담지 않고 장바구니 화면을 연다.
3. "Checkout"을 누른다.
4. 배송 정보를 입력하고 "Continue"를 누른다.
5. "Finish"를 누른다.

## 기대결과

3번에서 결제 단계로 넘어가지 않는다 (Checkout 버튼이 비활성이거나 안내 문구가 표시된다).

## 실제결과

- 정보 입력 화면으로 이동한다.
- 주문 확인 화면에 상품 없이 `Item total: $0`, `Tax: $0.00`, `Total: $0.00`이 표시된다.
- "Finish"를 누르면 "Thank you for your order!"가 표시되며 주문이 완료된다.

## 증거

상품이 없는 주문 확인 화면:

![빈 장바구니 주문 확인](images/BUG-010-empty-cart-overview.png)

## 비고

- 결함용 계정이 아닌 정상 계정에서 재현된다.
- 같은 화면에서 Item total만 `$0`로, 나머지는 `$0.00`로 표시되어 금액 형식도 일관되지 않다.
