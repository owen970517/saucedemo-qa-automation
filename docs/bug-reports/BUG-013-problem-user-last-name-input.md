# BUG-013: `problem_user` 계정에서 Last Name을 입력할 수 없어 결제를 진행할 수 없음

| 항목 | 내용 |
|---|---|
| 심각도 | Critical (결제를 완료할 수 없음, 우회 방법 없음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `problem_user` |
| 관련 TC | TC-CHK-015 (`test_checkout_completes_order[TC-CHK-015]`) |
| 재현율 | 100% |

## 재현 절차

1. `problem_user`로 로그인해 상품을 담고 장바구니에서 "Checkout"을 누른다.
2. First Name에 `Minsu`를 입력한다.
3. Last Name에 `Kim`을 입력한다.
4. Postal Code에 `04524`를 입력하고 "Continue"를 누른다.

## 기대결과

세 입력란에 입력한 값이 그대로 들어가고, 주문 확인 화면으로 이동한다.

## 실제결과

- Last Name 입력란은 비어 있다.
- Last Name에 입력한 글자가 First Name 입력란을 덮어쓴다. First Name 값이 `Minsu`에서 `m`(마지막으로 입력한 글자)으로 바뀐다.
- "Continue"를 누르면 "Error: Last Name is required" 오류가 표시되어 다음 단계로 갈 수 없다.

## 증거

입력 후 Continue를 누른 화면 (First Name `m`, Last Name 비어 있음):

![Last Name 입력 불가](images/BUG-013-last-name-input.png)

## 비고

`standard_user`에서는 같은 절차로 결제가 완료된다 (TC-CHK-001).
