# BUG-012: 배송 정보에 공백만 입력해도 필수값 검증을 통과함

| 항목 | 내용 |
|---|---|
| 심각도 | Minor (필수값 검증을 우회할 수 있음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `standard_user` |
| 관련 TC | TC-CHK-009 (`test_checkout_info_with_whitespace_only_is_rejected`) |
| 재현율 | 100% |

## 재현 절차

1. `standard_user`로 로그인해 상품 하나를 담고 장바구니에서 "Checkout"을 누른다.
2. First Name, Last Name, Postal Code에 각각 공백(스페이스) 한 칸만 입력한다.
3. "Continue"를 누른다.

## 기대결과

값이 없는 것으로 보고 "Error: First Name is required" 오류를 표시하며 화면에 머문다.

## 실제결과

오류 없이 주문 확인 화면(`/checkout-step-two.html`)으로 이동한다.

## 증거

자동화 테스트 실행 결과: Continue 후 URL이 `/checkout-step-two.html`로 바뀐다.

```
assert info.PATH in info.current_url   →  실패
```

## 비고

결함용 계정이 아닌 정상 계정에서 재현된다. 빈 값(`""`)은 정상적으로 거부된다 (TC-CHK-005 ~ 008).
입력값의 앞뒤 공백을 제거(trim)하지 않고 검증하는 것으로 보인다.
