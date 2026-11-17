# BUG-002: `problem_user` 계정에서 모든 상품에 같은 이미지가 표시됨

| 항목 | 내용 |
|---|---|
| 심각도 | Minor (기능은 동작하지만 상품을 이미지로 구분할 수 없음) |
| 발견일 | 2026-11-17 |
| 환경 | Windows 11, Chrome 157, https://www.saucedemo.com |
| 계정 | `problem_user` |
| 관련 TC | TC-INV-013 (`test_inventory_items_have_distinct_images[TC-INV-013]`) |
| 재현율 | 100% |

## 재현 절차

1. `problem_user`로 로그인한다.
2. 상품 목록의 상품 이미지를 확인한다.

## 기대결과

상품 6개에 각각 해당 상품의 이미지가 표시된다.

## 실제결과

상품 6개 모두 같은 이미지(강아지 사진, 파일명 `sl-404-*.jpg`)가 표시된다.

## 증거

![동일 이미지](images/BUG-002-same-image.png)

## 비고

`standard_user`에서는 상품마다 다른 이미지가 표시된다 (TC-INV-011).
