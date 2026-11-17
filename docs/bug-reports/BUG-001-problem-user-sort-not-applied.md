# BUG-001: `problem_user` 계정에서 정렬 옵션을 바꿔도 상품 순서가 바뀌지 않음

| 항목 | 내용 |
|---|---|
| 심각도 | Major (주요 기능이 동작하지 않음, 우회 방법 없음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `problem_user` |
| 관련 TC | TC-INV-012 (`test_inventory_sort_orders_products[TC-INV-012]`) |
| 재현율 | 100% |

## 재현 절차

1. `problem_user`로 로그인한다.
2. 상품 목록의 정렬 드롭다운에서 "Name (Z to A)"를 선택한다.

## 기대결과

- 상품이 이름 내림차순으로 표시된다 (첫 상품: "Test.allTheThings() T-Shirt (Red)").
- 드롭다운 표시가 "Name (Z to A)"로 바뀐다.

## 실제결과

- 상품 순서가 그대로다 (첫 상품: "Sauce Labs Backpack").
- 드롭다운 표시도 "Name (A to Z)"에 머문다.
- 나머지 정렬 옵션(가격 오름차순·내림차순)도 같은 증상이다.

## 증거

![정렬 미적용](images/BUG-001-sort-not-applied.png)

## 비고

`standard_user`에서는 같은 절차가 정상 동작한다 (TC-INV-003). SauceDemo가 테스트 연습용으로 결함을 넣어 둔 계정이다.
