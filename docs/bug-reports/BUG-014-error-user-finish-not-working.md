# BUG-014: `error_user` 계정에서 Finish 버튼이 동작하지 않아 주문을 완료할 수 없음

| 항목 | 내용 |
|---|---|
| 심각도 | Critical (결제를 완료할 수 없음, 우회 방법 없음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `error_user` |
| 관련 TC | TC-CHK-016 (`test_checkout_completes_order[TC-CHK-016]`) |
| 재현율 | 100% |

## 재현 절차

1. `error_user`로 로그인해 상품을 담고 장바구니에서 "Checkout"을 누른다.
2. First Name `Minsu`, Last Name `Kim`, Postal Code `04524`를 입력하고 "Continue"를 누른다.
3. 주문 확인 화면에서 "Finish"를 누른다.

## 기대결과

주문 완료 화면으로 이동하고 "Thank you for your order!"가 표시된다.

## 실제결과

- "Finish"를 눌러도 화면이 바뀌지 않는다 (`/checkout-step-two.html`에 머묾). 사용자에게 보이는 오류 문구도 없다.
- 브라우저 콘솔에 오류가 기록된다: `Uncaught TypeError: wa.cesetRart is not a function`

## 함께 발견한 증상

2번에서 Last Name 입력란에 글자가 입력되지 않는다 (값이 비어 있음). 그런데도 "Continue"를 누르면 필수값 오류 없이 주문 확인 화면으로 넘어간다.

![Last Name이 비어 있는 입력 화면](images/BUG-014-last-name-empty.png)

## 증거

- 위 스크린샷 (입력 직후 Last Name이 비어 있음)
- 브라우저 콘솔 로그 (Finish 클릭 시): `Uncaught TypeError: wa.cesetRart is not a function`

## 비고

`standard_user`에서는 같은 절차로 결제가 완료된다 (TC-CHK-001).
