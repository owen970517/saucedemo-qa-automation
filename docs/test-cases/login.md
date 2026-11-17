# 로그인 테스트 케이스

- 대상: https://www.saucedemo.com 로그인 화면, 로그아웃, 로그인 필요 페이지 접근 제어
- 자동화 코드: [`tests/web/test_login.py`](../../tests/web/test_login.py)
- 테스트 데이터: [`testdata/users.json`](../../testdata/users.json), [`testdata/login.json`](../../testdata/login.json)

## 1. 테스트 설계

### 1.1 동등분할

입력값을 "같은 결과를 내는 그룹"으로 나누고, 그룹마다 대표값 하나씩만 테스트한다.

| 입력 | 그룹 | 대표값 | 유효 여부 |
|---|---|---|---|
| 아이디 | 등록된 정상 계정 | `standard_user` | 유효 |
| 아이디 | 등록됐지만 잠긴 계정 | `locked_out_user` | 무효 |
| 아이디 | 등록되지 않은 계정 | `no_such_user` | 무효 |
| 아이디 | 대소문자만 다른 계정 | `STANDARD_USER` | 무효 |
| 아이디 | 빈 값 | (입력 안 함) | 무효 |
| 비밀번호 | 올바른 값 | 유효한 비밀번호 | 유효 |
| 비밀번호 | 틀린 값 | `wrong_password` | 무효 |
| 비밀번호 | 빈 값 | (입력 안 함) | 무효 |

### 1.2 결정 테이블

아이디와 비밀번호 조건의 조합별 기대 결과. 결과가 같은 조합은 하나로 합쳤다.

| 규칙 | 아이디 | 비밀번호 | 기대 결과 | TC |
|---|---|---|---|---|
| R1 | 정상 계정 | 올바름 | 상품 목록으로 이동 | TC-LOGIN-001 |
| R2 | 잠긴 계정 | 올바름 | 오류: 계정 잠김 | TC-LOGIN-002 |
| R3 | 정상 계정 | 틀림 | 오류: 불일치 | TC-LOGIN-003 |
| R4 | 미등록 계정 | (무관) | 오류: 불일치 | TC-LOGIN-004 |
| R5 | 빈 값 | 입력됨 | 오류: 아이디 필수 | TC-LOGIN-005 |
| R6 | 입력됨 | 빈 값 | 오류: 비밀번호 필수 | TC-LOGIN-006 |
| R7 | 빈 값 | 빈 값 | 오류: 아이디 필수 (아이디를 먼저 검증) | TC-LOGIN-007 |

R3과 R4의 오류 문구가 같아야 한다. 문구가 다르면 공격자가 "이 아이디는 존재한다"는 사실을 알아낼 수 있기 때문이다.

### 1.3 상태전이

```
[로그아웃 상태] --올바른 로그인--> [로그인 상태] --로그아웃--> [로그아웃 상태]
       |                                                        |
       +-- 보호 페이지 직접 접근 → 로그인 화면 + 오류 (TC-012)    +-- 뒤로가기 → 로그인 화면 + 오류 (TC-013)
```

## 2. 테스트 케이스

공통 사전조건: 로그아웃 상태에서 로그인 화면을 연다 (별도 표기가 없는 경우).

| ID | 제목 | 절차 | 기대결과 | 우선순위 | 설계 기법 | 구분 |
|---|---|---|---|---|---|---|
| TC-LOGIN-001 | 정상 계정으로 로그인 | 1. `standard_user`와 올바른 비밀번호 입력<br>2. Login 클릭 | URL이 `/inventory.html`이고 화면 제목이 "Products" | P1 | 동등분할(유효), 결정 테이블 R1 | 긍정 |
| TC-LOGIN-002 | 잠긴 계정으로 로그인 | 1. `locked_out_user`와 올바른 비밀번호 입력<br>2. Login 클릭 | 로그인 화면 유지, 오류 "Epic sadface: Sorry, this user has been locked out." | P1 | 동등분할(무효), R2 | 부정 |
| TC-LOGIN-003 | 틀린 비밀번호로 로그인 | 1. `standard_user`와 `wrong_password` 입력<br>2. Login 클릭 | 오류 "Epic sadface: Username and password do not match any user in this service" | P1 | 동등분할(무효), R3 | 부정 |
| TC-LOGIN-004 | 미등록 아이디로 로그인 | 1. `no_such_user`와 올바른 비밀번호 입력<br>2. Login 클릭 | TC-003과 같은 불일치 오류 | P2 | 동등분할(무효), R4 | 부정 |
| TC-LOGIN-005 | 아이디 없이 로그인 | 1. 비밀번호만 입력<br>2. Login 클릭 | 오류 "Epic sadface: Username is required" | P2 | 결정 테이블 R5 | 부정 |
| TC-LOGIN-006 | 비밀번호 없이 로그인 | 1. 아이디만 입력<br>2. Login 클릭 | 오류 "Epic sadface: Password is required" | P2 | 결정 테이블 R6 | 부정 |
| TC-LOGIN-007 | 아무것도 입력하지 않고 로그인 | 1. Login 클릭 | 오류 "Epic sadface: Username is required" | P3 | 결정 테이블 R7 | 부정 |
| TC-LOGIN-008 | 대소문자가 다른 아이디로 로그인 | 1. `STANDARD_USER`와 올바른 비밀번호 입력<br>2. Login 클릭 | 불일치 오류 (아이디는 대소문자를 구분) | P3 | 동등분할(무효) | 부정 |
| TC-LOGIN-009 | 오류 메시지 닫기 | 사전조건: TC-007로 오류 표시<br>1. 오류 메시지의 X 버튼 클릭 | 오류 메시지가 사라짐 | P3 | 상태전이 | 긍정 |
| TC-LOGIN-010 | Enter 키로 로그인 | 1. 정상 계정 정보 입력<br>2. 비밀번호 입력란에서 Enter | 상품 목록 화면으로 이동 | P3 | 경험 기반 | 긍정 |
| TC-LOGIN-011 | 로그아웃 | 사전조건: `standard_user`로 로그인<br>1. 메뉴 열기<br>2. Logout 클릭 | 로그인 화면으로 이동, 아이디 입력란이 비어 있음 | P1 | 상태전이 | 긍정 |
| TC-LOGIN-012 | 로그인 없이 보호 페이지 직접 접근 | 1. `/inventory.html` URL로 직접 이동 | 로그인 화면으로 이동, 오류 "Epic sadface: You can only access '/inventory.html' when you are logged in." | P1 | 상태전이 | 부정 |
| TC-LOGIN-013 | 로그아웃 후 뒤로가기 | 사전조건: 로그인 후 로그아웃<br>1. 브라우저 뒤로가기 | 상품 목록이 보이지 않고 로그인 화면 + TC-012와 같은 오류 | P2 | 상태전이 | 부정 |
| TC-LOGIN-014 | 응답이 느린 계정으로 로그인 | 1. `performance_glitch_user`와 올바른 비밀번호 입력<br>2. Login 클릭 | 지연이 있어도 대기 시간(10초) 안에 상품 목록 화면 표시 | P2 | 동등분할(유효) | 경계 |

우선순위: P1 = 실패하면 서비스를 쓸 수 없음, P2 = 주요 기능 오류, P3 = 사용성·보조 기능.

## 3. 자동화 범위에서 제외한 것

| 항목 | 이유 |
|---|---|
| `problem_user`, `error_user`, `visual_user` 로그인 | 로그인 자체는 정상이고, 이상 동작은 상품·결제 화면에서 드러나므로 해당 기능 TC에서 다룬다 |
| 로그인 시도 횟수 제한, 세션 만료 | 대상 사이트에 해당 기능이 없다 |
| 화면 디자인(색, 정렬) | 기능 자동화 범위 밖. 필요하면 시각 회귀 도구로 별도 검증 |
