# SauceDemo 웹 테스트 자동화

연습용 쇼핑몰 [SauceDemo](https://www.saucedemo.com)를 대상으로 테스트 케이스를 설계하고, Selenium과 pytest로 자동화한 프로젝트입니다. 로그인, 상품 목록, 장바구니, 결제 4개 기능에 테스트 62개가 있고, 테스트하면서 찾은 결함 14건을 결함 리포트로 정리했습니다.

## 무엇을 테스트하나

| 기능 | TC 수 | 테스트 케이스 문서 | 테스트 코드 |
|---|---|---|---|
| 로그인 | 14 | [login.md](docs/test-cases/login.md) | [test_login.py](tests/web/test_login.py) |
| 상품 목록·정렬·상세 | 16 | [inventory.md](docs/test-cases/inventory.md) | [test_inventory.py](tests/web/test_inventory.py) |
| 장바구니 | 16 | [cart.md](docs/test-cases/cart.md) | [test_cart.py](tests/web/test_cart.py) |
| 결제 | 16 | [checkout.md](docs/test-cases/checkout.md) | [test_checkout.py](tests/web/test_checkout.py) |

TC 문서마다 동등분할, 경계값, 결정 테이블, 상태전이 중 어떤 기법으로 케이스를 뽑았는지 적었고, 자동화하지 않은 항목은 그 이유와 함께 따로 모아 두었습니다.

SauceDemo에는 일부러 결함을 넣어 둔 계정(`problem_user`, `error_user`, `visual_user`)이 있습니다. 정상 계정으로 확인한 시나리오를 이 계정들로 다시 돌려서 결함을 찾았습니다.

## 찾은 결함

| ID | 내용 | 관련 TC |
|---|---|---|
| [BUG-001](docs/bug-reports/BUG-001-problem-user-sort-not-applied.md) | `problem_user`: 정렬 옵션을 바꿔도 상품 순서가 그대로임 | TC-INV-012 |
| [BUG-002](docs/bug-reports/BUG-002-problem-user-same-image.md) | `problem_user`: 모든 상품에 같은 이미지가 표시됨 | TC-INV-013 |
| [BUG-003](docs/bug-reports/BUG-003-problem-user-wrong-detail.md) | `problem_user`: 클릭한 상품과 다른 상품의 상세 화면이 열림 | TC-INV-014 |
| [BUG-004](docs/bug-reports/BUG-004-error-user-sort-alert.md) | `error_user`: 정렬하면 오류 알림창이 뜨고 정렬되지 않음 | TC-INV-015 |
| [BUG-005](docs/bug-reports/BUG-005-visual-user-price-mismatch.md) | `visual_user`: 목록의 가격과 상세 화면의 가격이 다름 | TC-INV-016 |
| [BUG-006](docs/bug-reports/BUG-006-cart-shared-between-users.md) | 다른 계정으로 다시 로그인해도 이전 사용자의 장바구니가 보임 | TC-CART-011 |
| [BUG-007](docs/bug-reports/BUG-007-reset-app-state-keeps-remove-button.md) | "Reset App State" 후에도 상품 버튼이 "Remove"로 남음 | TC-CART-012 |
| [BUG-008](docs/bug-reports/BUG-008-some-items-cannot-be-added.md) | `problem_user`, `error_user`: 일부 상품이 장바구니에 담기지 않음 | TC-CART-013, 015 |
| [BUG-009](docs/bug-reports/BUG-009-item-cannot-be-removed.md) | `problem_user`, `error_user`: 목록의 "Remove"가 동작하지 않음 | TC-CART-014, 016 |
| [BUG-010](docs/bug-reports/BUG-010-checkout-with-empty-cart.md) | 빈 장바구니로 $0 주문을 완료할 수 있음 | TC-CHK-013 |
| [BUG-011](docs/bug-reports/BUG-011-checkout-step-one-can-be-skipped.md) | URL로 바로 이동하면 배송 정보 없이 주문할 수 있음 | TC-CHK-014 |
| [BUG-012](docs/bug-reports/BUG-012-checkout-accepts-whitespace-only.md) | 배송 정보에 공백만 넣어도 필수값 검증을 통과함 | TC-CHK-009 |
| [BUG-013](docs/bug-reports/BUG-013-problem-user-last-name-input.md) | `problem_user`: Last Name을 입력할 수 없어 결제가 막힘 | TC-CHK-015 |
| [BUG-014](docs/bug-reports/BUG-014-error-user-finish-not-working.md) | `error_user`: Finish 버튼이 동작하지 않아 주문을 완료할 수 없음 | TC-CHK-016 |

결함 리포트마다 심각도, 재현 절차, 기대결과와 실제결과, 원인 추정을 적었습니다. 화면으로 보여 줄 수 있는 결함 10건은 캡처도 붙였습니다.

## 실행 방법

Python 3.12와 Chrome이 필요합니다. 브라우저 드라이버는 Selenium이 설치된 Chrome 버전에 맞춰 자동으로 받습니다. 테스트 대상이 인터넷에 있는 사이트라 네트워크 연결도 있어야 합니다.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1      # macOS·Linux: source .venv/bin/activate
pip install -r requirements.txt
```

자주 쓰는 실행 명령입니다.

| 목적 | 명령 |
|---|---|
| 전체 실행 (브라우저 창이 뜸) | `pytest` |
| 창 없이 4개 병렬 실행 (약 4분) | `pytest --headless -n 4` |
| 핵심 흐름만 | `pytest -m smoke --headless` |
| 기능 하나만 | `pytest tests/web/test_cart.py --headless` |
| 테스트 함수 하나만 | `pytest -k test_login_with_valid_user` |
| parametrize된 TC 하나만 | `pytest -k TC-CHK-007` |
| 브라우저 없이 도는 단위 테스트 | `pytest -m unit` |
| Firefox로 실행 | `pytest --browser firefox --headless` |

설정은 환경변수로도 바꿀 수 있습니다(`BASE_URL`, `BROWSER`, `HEADLESS`, `EXPLICIT_WAIT` 등). 명령줄 옵션을 주면 환경변수보다 우선합니다. 기본값은 [config/settings.py](config/settings.py)에 있습니다.

### 결과 읽는 법

정상적으로 끝나면 `passed`와 `xfailed`만 나옵니다. `xfailed`는 위 결함이 아직 남아 있다는 뜻입니다. `failed`가 나오면 새 결함이거나 환경 문제이고, 알려진 결함이 고쳐져서 테스트가 예상과 달리 통과해도 `failed`로 표시됩니다. 그때는 해당 테스트의 결함 표시를 지우고 결함 리포트를 닫으면 됩니다.

## Allure 리포트

테스트를 실행하면 결과가 `allure-results/`에 쌓입니다. [Allure CLI](https://allurereport.org/docs/install/)가 설치되어 있으면 아래 명령으로 리포트를 볼 수 있습니다.

```powershell
allure serve allure-results
```

리포트의 테스트 제목, 절차, 기대결과, 심각도는 TC 문서에서 읽어 옵니다. 테스트가 실패하면 그 순간의 스크린샷, URL, 페이지 소스, 브라우저 콘솔 로그가 함께 첨부됩니다.

![기능별 결과](docs/images/allure-behaviors.png)

![실패 분류](docs/images/allure-categories.png)

![실행 결과 그래프](docs/images/allure-graph.png)

## 폴더 구조

```
config/          실행 설정, Allure 분류 규칙
docs/
  test-cases/    기능별 테스트 케이스 문서
  bug-reports/   결함 리포트와 캡처
pages/web/       Page Object (화면별 요소와 동작)
  components/    여러 화면에 공통으로 나오는 헤더, 장바구니 목록
tests/
  web/           기능별 테스트
  unit/          자동화 코드 자체의 단위 테스트
testdata/        계정, 상품, 로그인·결제 입력값 (JSON)
utils/           드라이버 생성, 리포트 첨부, TC 문서 읽기
conftest.py      명령줄 옵션, 브라우저 fixture, 리포트 연동
```

## 설계할 때 정한 것

테스트마다 `@pytest.mark.tc("TC-CART-003")`처럼 TC ID를 붙입니다. TC ID가 없거나 문서에 없는 ID면 테스트가 바로 실패하므로, 코드와 문서가 어긋난 채로 남지 않습니다.

알려진 결함이 있는 테스트는 `known_bug("BUG-008-...md")`로 표시합니다. 결함이 일으키는 오류(대부분 검증 실패, BUG-004는 알림창)만 예상된 실패로 인정합니다. 요소를 못 찾거나 네트워크가 끊겨서 실패하면 그대로 실패로 보고하므로, 환경 문제가 알려진 결함 뒤에 숨지 않습니다.

테스트마다 브라우저를 새로 엽니다. 시간은 더 걸리지만 앞 테스트의 장바구니나 로그인 상태가 다음 테스트에 남지 않습니다.

대기는 조건이 충족될 때까지 기다리는 explicit wait만 쓰고 `time.sleep`은 쓰지 않습니다. 요소를 찾고 누르는 동작은 모두 [pages/base_page.py](pages/base_page.py)를 거치기 때문에, 화면별 Page Object에서는 대기를 따로 신경 쓰지 않아도 됩니다.

모바일(Appium) 테스트를 추가할 수 있도록 `pages/mobile/`, `tests/mobile/` 폴더와 `--platform` 옵션을 만들어 두었지만, 아직 구현하지는 않았습니다.
