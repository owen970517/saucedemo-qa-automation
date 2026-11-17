# BUG-004: `error_user` 계정에서 정렬 시 오류 알림창이 뜨고 정렬되지 않음

| 항목 | 내용 |
|---|---|
| 심각도 | Major (주요 기능이 동작하지 않고, 내부 오류 정보가 사용자에게 노출됨) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `error_user` |
| 관련 TC | TC-INV-015 (`test_inventory_sort_orders_products[TC-INV-015]`) |
| 재현율 | 100% |

## 재현 절차

1. `error_user`로 로그인한다.
2. 상품 목록의 정렬 드롭다운에서 "Name (Z to A)"를 선택한다.

## 기대결과

상품이 이름 내림차순으로 표시된다.

## 실제결과

- 브라우저 알림창(alert)이 뜬다: `Sorting is broken! This error has been reported to Backtrace.`
- 알림창을 닫아도 상품 순서는 그대로이고, 드롭다운 표시도 "Name (A to Z)"에 머문다.
- 나머지 정렬 옵션도 같은 증상이다.

## 증거

알림창이 떠 있는 동안에는 브라우저 스크린샷을 찍을 수 없어 알림창 문구를 기록했다.
자동화 테스트에서는 알림창 때문에 다음 동작에서 `UnexpectedAlertPresentException`이 발생한다.

## 비고

`standard_user`에서는 같은 절차가 정상 동작한다 (TC-INV-003).
