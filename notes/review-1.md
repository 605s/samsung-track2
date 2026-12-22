# 문제 1 코드 리뷰 (review-diff — 수정 대화를 모르는 서브에이전트)

결론: 범위 · 기능 유지 · 요청 완료를 모두 지켰다. 필수 수정 없음.

## 확인 결과

| 확인 항목 | 결과 | 근거 |
|---|---|---|
| 범위: 수정 파일만 바뀌었나 | 지킴 | `git diff baseline-1 --stat`: `catalog/models.py`, `catalog/views.py` 2개 — 검증 기준의 수정 파일과 같다 |
| 범위: 테스트 · 검증 도구 · seed 그대로 | 지킴 | diff에 `harness/` · `catalog/tests/` · seed · `bakery/diagnostics.py` · 템플릿 변경 없음 |
| 기능 유지 | 통과 | `[영향 범위] 바꿀 코드 8곳 → 영향을 받는 기능 8개 · 그중 테스트가 없는 기능 0개` · `[회귀 테스트] 7개 중 7개 통과` |
| 상품 상세의 별점 | 통과 | `test_r5_rating_in_detail` 통과 — 상세는 미리 읽은 값이 없어 기존 조회로 간다(`models.py` `hasattr` 분기) |
| 요청 완료(쿼리 수가 상품 수와 무관) | 통과 | `[재현 테스트] 1개 중 1개 통과` |
| 제약 1 페이지 나누기 금지 | 지킴 | Paginator · 슬라이스 없음 |
| 제약 2 · R7 캐시 금지 | 지킴 | cache 사용 없음, 요청마다 조회 |
| 재고 · 리뷰 JOIN 부풀림 | 없음 | `views.py` `_sum_per_product`가 재고와 리뷰를 따로 상관 서브쿼리로 잰다 |
| 반올림 | 지킴 | `Decimal.quantize(..., ROUND_HALF_UP)` 그대로 |
| 테스트 데이터에 맞춘 분기 · 상수 | 없음 | 분기는 미리 읽은 값이 있는지 보는 `hasattr` 둘뿐 |

## 지적

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | 없음 | 없음 |
| 참고 | `catalog/models.py:58` | 재료 정렬이 DB `order_by("name")`에서 Python `sorted()`로 바뀌었다. SQLite 기본(BINARY) 정렬과 Python 문자 코드 순서가 같아 지금은 결과가 같다(R3 통과). DB를 바꿔 한국어 collation이 달라지면 어긋날 수 있다 | 지금은 고칠 필요 없음. DB를 옮길 때 `Prefetch("ingredients", queryset=Ingredient.objects.order_by("name"))` 방식을 검토 |
