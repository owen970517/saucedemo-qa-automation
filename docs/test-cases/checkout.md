# 결제 흐름 테스트 케이스

- 대상: 배송 정보 입력(`/checkout-step-one.html`) → 주문 확인(`/checkout-step-two.html`) → 주문 완료(`/checkout-complete.html`)
- 자동화 코드: [`tests/web/test_checkout.py`](../../tests/web/test_checkout.py)
- 테스트 데이터: [`testdata/checkout.json`](../../testdata/checkout.json), [`testdata/products.json`](../../testdata/products.json)

## 1. 테스트 설계

### 1.1 상태전이

```
            Checkout            Continue(유효)          Finish            Back Home
[장바구니] ─────────▶ [정보 입력] ─────────────▶ [주문 확인] ────────▶ [주문 완료] ─────────▶ [상품 목록]
     ▲                  │   │                        │
     └──── Cancel ──────┘   └─ Continue(무효): 머묾   └── Cancel ──▶ [상품 목록] (장바구니 유지)
```

| 현재 화면 | 이벤트 | 다음 화면 | TC |
|---|---|---|---|
| 장바구니 | Checkout | 정보 입력 | TC-CHK-001 |
| 정보 입력 | Continue (유효한 정보) | 주문 확인 | TC-CHK-001 |
| 정보 입력 | Continue (무효한 정보) | 정보 입력 + 오류 | TC-CHK-005 ~ 009 |
| 정보 입력 | Cancel | 장바구니 (상품 유지) | TC-CHK-010 |
| 주문 확인 | Finish | 주문 완료 (장바구니 비움) | TC-CHK-001 |
| 주문 확인 | Cancel | 상품 목록 (장바구니 유지) | TC-CHK-011 |
| 주문 완료 | Back Home | 상품 목록 | TC-CHK-012 |

허용되면 안 되는 전이도 확인한다.

| 허용되면 안 되는 전이 | TC |
|---|---|
| 빈 장바구니 → 결제 진행 | TC-CHK-013 |
| 정보 입력을 건너뛰고 주문 확인 화면으로 직접 이동 | TC-CHK-014 |

### 1.2 결정 테이블 (배송 정보 필수값)

| 규칙 | First Name | Last Name | Postal Code | 기대 결과 | TC |
|---|---|---|---|---|---|
| R1 | 입력 | 입력 | 입력 | 주문 확인으로 이동 | TC-CHK-001 |
| R2 | 빈 값 | 입력 | 입력 | 오류: First Name 필수 | TC-CHK-005 |
| R3 | 입력 | 빈 값 | 입력 | 오류: Last Name 필수 | TC-CHK-006 |
| R4 | 입력 | 입력 | 빈 값 | 오류: Postal Code 필수 | TC-CHK-007 |
| R5 | 빈 값 | 빈 값 | 빈 값 | 오류: First Name 필수 (위에서부터 검증) | TC-CHK-008 |
| R6 | 공백만 | 공백만 | 공백만 | 오류 (공백은 값이 아님) | TC-CHK-009 |

### 1.3 금액 계산 검증

| 항목 | 기대값 계산 방법 |
|---|---|
| Item total | 주문 확인 화면에 표시된 상품 가격의 합 |
| Tax | Item total × 8%, 센트 단위 반올림 |
| Total | Item total + Tax |

- 세율 8%는 요구사항 문서가 없어 **실제 화면의 금액에서 역산한 값**이다 ($7.99 → $0.64, $39.98 → $3.20, $129.94 → $10.40으로 확인).
  실제 프로젝트라면 기획 문서의 세율을 기준으로 삼아야 한다.
- 금액은 `Decimal`로 계산한다. float로 계산하면 `129.94 * 0.08` 같은 값에 오차가 생겨 반올림 결과가 달라질 수 있다.

### 1.4 경계값

| 대상 | 경계 | TC |
|---|---|---|
| 주문 상품 수 | 최솟값 1 | TC-CHK-003 |
| 주문 상품 수 | 최댓값 6 (전체 상품) | TC-CHK-004 |
| 주문 상품 수 | 0 (무효) | TC-CHK-013 |

## 2. 테스트 케이스

공통 사전조건: 별도 표기가 없으면 `standard_user`로 로그인해 있다. 배송 정보는 기준 데이터의 고객 정보(Minsu / Kim / 04524)를 쓴다.

| ID | 제목 | 절차 | 기대결과 | 우선순위 | 설계 기법 | 구분 |
|---|---|---|---|---|---|---|
| TC-CHK-001 | 정상 결제 (처음부터 끝까지) | 사전조건: 상품 2개를 담고 장바구니 화면<br>1. Checkout 클릭<br>2. 배송 정보 입력 후 Continue<br>3. Finish 클릭 | 단계마다 다음 화면으로 이동, 완료 화면에 "Thank you for your order!" 표시, 장바구니 배지가 사라짐 | P1 | 상태전이, 결정 테이블 R1 | 긍정 |
| TC-CHK-002 | 주문 확인 화면의 상품 목록 | 사전조건: 상품 2개를 담음<br>1. 주문 확인 화면까지 진행 | 상품의 이름·설명·가격이 장바구니와 같고 수량은 각각 1 | P1 | 동등분할 | 긍정 |
| TC-CHK-003 | 금액 계산 (상품 1개) | 사전조건: 상품 1개를 담음<br>1. 주문 확인 화면까지 진행 | Item total, Tax, Total이 1.3의 계산과 일치 | P1 | 경계값(최소) | 경계 |
| TC-CHK-004 | 금액 계산 (상품 6개) | 사전조건: 상품 6개를 모두 담음<br>1. 주문 확인 화면까지 진행 | Item total, Tax, Total이 1.3의 계산과 일치 | P1 | 경계값(최대) | 경계 |
| TC-CHK-005 | First Name 누락 | 1. First Name을 비우고 Continue | 오류 "Error: First Name is required", 화면 유지 | P2 | 결정 테이블 R2 | 부정 |
| TC-CHK-006 | Last Name 누락 | 1. Last Name을 비우고 Continue | 오류 "Error: Last Name is required", 화면 유지 | P2 | 결정 테이블 R3 | 부정 |
| TC-CHK-007 | Postal Code 누락 | 1. Postal Code를 비우고 Continue | 오류 "Error: Postal Code is required", 화면 유지 | P2 | 결정 테이블 R4 | 부정 |
| TC-CHK-008 | 모든 정보 누락 | 1. 아무것도 입력하지 않고 Continue | 오류 "Error: First Name is required", 화면 유지 | P3 | 결정 테이블 R5 | 부정 |
| TC-CHK-009 | 공백만 입력 | 1. 세 입력란에 공백 한 칸씩 입력하고 Continue | 다음 단계로 넘어가지 않음 | P2 | 결정 테이블 R6 | 부정 |
| TC-CHK-010 | 정보 입력 단계에서 취소 | 사전조건: 상품 2개를 담고 정보 입력 화면<br>1. Cancel 클릭 | 장바구니 화면으로 이동, 상품 2개 유지 | P2 | 상태전이 | 긍정 |
| TC-CHK-011 | 주문 확인 단계에서 취소 | 사전조건: 상품 2개를 담고 주문 확인 화면<br>1. Cancel 클릭 | 상품 목록으로 이동, 배지 2 유지 (주문되지 않음) | P2 | 상태전이 | 긍정 |
| TC-CHK-012 | 주문 완료 후 홈으로 | 사전조건: 상품 1개 주문 완료<br>1. Back Home 클릭 | 상품 목록으로 이동, 배지 없음, 주문한 상품의 버튼이 "Add to cart" | P2 | 상태전이 | 긍정 |
| TC-CHK-013 | 빈 장바구니로 결제 시도 | 사전조건: 빈 장바구니 화면<br>1. Checkout 클릭 | 결제 단계로 넘어가지 않고 장바구니 화면에 머묾 | P1 | 경계값(0), 상태전이(무효) | 부정 |
| TC-CHK-014 | 정보 입력을 건너뛰고 주문 확인 접근 | 사전조건: 상품 1개를 담음 (배송 정보 미입력)<br>1. `/checkout-step-two.html`로 직접 이동 | 주문 확인 화면이 열리지 않음 | P1 | 상태전이(무효) | 부정 |
| TC-CHK-015 | `problem_user`: 정상 결제 | 사전조건: `problem_user`로 로그인 | TC-CHK-001과 같음 | P1 | 동등분할(계정) | 긍정 |
| TC-CHK-016 | `error_user`: 정상 결제 | 사전조건: `error_user`로 로그인 | TC-CHK-001과 같음 | P1 | 동등분할(계정) | 긍정 |

## 3. 발견한 결함

아래 TC는 실제 실행에서 실패해 결함으로 기록했다. 자동화 테스트에는 `xfail`(사유 = 결함 리포트)을 달았다.
BUG-010 ~ 012는 **정상 계정(`standard_user`)에서 재현**된다.

| TC | 결함 리포트 | 요약 |
|---|---|---|
| TC-CHK-013 | [BUG-010](../bug-reports/BUG-010-checkout-with-empty-cart.md) | 빈 장바구니로 $0 주문을 완료할 수 있음 |
| TC-CHK-014 | [BUG-011](../bug-reports/BUG-011-checkout-step-one-can-be-skipped.md) | 배송 정보 입력 없이 주문을 완료할 수 있음 |
| TC-CHK-009 | [BUG-012](../bug-reports/BUG-012-checkout-accepts-whitespace-only.md) | 공백만 입력해도 필수값 검증을 통과함 |
| TC-CHK-015 | [BUG-013](../bug-reports/BUG-013-problem-user-last-name-input.md) | Last Name을 입력할 수 없어 결제를 진행할 수 없음 |
| TC-CHK-016 | [BUG-014](../bug-reports/BUG-014-error-user-finish-not-working.md) | Finish 버튼이 동작하지 않아 주문을 완료할 수 없음 |

## 4. 판정을 보류한 동작

| 동작 | 보류 이유 |
|---|---|
| Postal Code에 문자(`abc`)나 특수문자(`!!`)를 넣어도 통과 | 우편번호 형식 요구사항이 없다. 영국·캐나다처럼 문자가 들어가는 우편번호도 있어 결함으로 단정할 수 없다 |
| 이름에 숫자·특수문자를 넣어도 통과 | 이름 형식 요구사항이 없다 |

## 5. 자동화 범위에서 제외한 것

| 항목 | 이유 |
|---|---|
| 결제 수단·배송 방법 표시 ("SauceCard #31337" 등) | 고정 문구이고 선택 기능이 없다 |
| "Generate PDF order" 버튼 | 파일 다운로드 검증은 브라우저별 설정이 필요해 이번 범위에서 제외 |
| 로그인 없이 결제 URL 직접 접근 | 접근 제어는 TC-LOGIN-012와 같은 동등 그룹이다 |
| 실제 결제 승인 | 대상 사이트에 결제 연동이 없다 |
