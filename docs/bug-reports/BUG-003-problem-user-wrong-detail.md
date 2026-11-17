# BUG-003: `problem_user` 계정에서 클릭한 상품과 다른 상품의 상세 화면이 열림

| 항목 | 내용 |
|---|---|
| 심각도 | Critical (사용자가 의도하지 않은 상품을 구매할 수 있음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `problem_user` |
| 관련 TC | TC-INV-014 (`test_item_detail_matches_inventory_item[TC-INV-014]`) |
| 재현율 | 100% |

## 재현 절차

1. `problem_user`로 로그인한다.
2. 상품 목록에서 첫 번째 상품 "Sauce Labs Backpack" ($29.99)의 이름을 클릭한다.

## 기대결과

"Sauce Labs Backpack" ($29.99)의 상세 화면이 열린다.

## 실제결과

"Sauce Labs Fleece Jacket" ($49.99)의 상세 화면이 열린다. (URL: `/inventory-item.html?id=5`)

## 증거

![다른 상품의 상세](images/BUG-003-wrong-detail.png)

## 비고

`standard_user`에서는 같은 상품을 클릭하면 `id=4`(Backpack)의 상세가 열린다 (TC-INV-007).
목록의 링크가 잘못된 상품 id로 연결된 것으로 보인다.
