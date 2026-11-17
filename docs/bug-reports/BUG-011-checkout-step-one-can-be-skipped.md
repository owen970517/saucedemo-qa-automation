# BUG-011: URL로 직접 이동하면 배송 정보 입력 없이 주문을 완료할 수 있음

| 항목 | 내용 |
|---|---|
| 심각도 | Major (배송 정보가 없는 주문이 생성됨) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `standard_user` |
| 관련 TC | TC-CHK-014 (`test_checkout_overview_without_customer_info_is_blocked`) |
| 재현율 | 100% |

## 재현 절차

1. `standard_user`로 로그인한다.
2. "Sauce Labs Backpack"을 장바구니에 담는다.
3. 주소창에 `https://www.saucedemo.com/checkout-step-two.html`을 입력해 직접 이동한다. (배송 정보 입력 화면을 거치지 않음)
4. "Finish"를 누른다.

## 기대결과

3번에서 주문 확인 화면이 열리지 않고, 배송 정보 입력 화면이나 장바구니로 보내진다.

## 실제결과

- 주문 확인 화면이 열리고 금액(`Item total: $29.99`, `Total: $32.39`)이 표시된다.
- "Finish"를 누르면 주문 완료 화면(`/checkout-complete.html`)으로 이동한다.

## 증거

자동화 테스트 실행 결과: 직접 이동한 뒤의 URL이 `/checkout-step-two.html`로 유지된다.

```
assert overview.PATH not in overview.current_url   →  실패
```

## 비고

결함용 계정이 아닌 정상 계정에서 재현된다. 필수값 검증이 화면(1단계의 Continue 버튼)에만 있고, 다음 단계 진입 시에는 다시 확인하지 않는 것으로 보인다.
