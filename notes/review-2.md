# 문제 2 코드 리뷰 (review-diff · baseline-2 → fixed-2)

## 결론
필수 수정 없음. 범위를 지켰고(수정 파일 5개와 notes만 바뀜) 회귀 4/4, 재현 3/3이 통과했다. 완료 조건과 제약 1~4도 지켰다.

## 확인 결과

| 확인 항목 | 결과 | 근거 |
|---|---|---|
| 범위: 「수정 파일」만 바뀌었나 | 지켰다 | `git diff --stat baseline-2 fixed-2`: context_processors.py · pricing.py(새 파일) · shop_views.py · templatetags/member.py · header_extra.html · notes/FEATURE_MAP.md |
| 범위: 테스트 · harness · 제공 도구 · seed · settings 그대로 | 그대로 | diff에 없음. `bakery/settings.py:69` `{"basic": 0, "gold": 10}` 그대로(제약 3) |
| 기능 유지(P1~P4) | 통과 | `[회귀 테스트] 4개 중 4개 통과` |
| 문제 1 공유 기능(상세의 별점 · R5) | 통과 | `check.py 1`: `[회귀 테스트] 7개 중 7개 통과` |
| 영향 범위에서 테스트 없는 기능 | 0개 | `[영향 범위] 바꿀 코드 11곳 → 영향을 받는 기능 7개 · 그중 테스트가 없는 기능 0개` |
| 요청 완료 C1 · G1 | 통과 | `catalog/shop_views.py:63`, `:82`가 공용 `member_price`를 쓴다 · 배너 `header_extra.html:11` `{{ member_discount_rate }}` |
| 제약 1 · 2 | 지켰다 | 설정 읽기 `catalog/pricing.py:13` 한 곳, 버림 규칙은 pricing.py에만. G2 통과 |
| 제약 4 | 지켰다 | `templates/catalog/` 그대로, 배너 글자 「골드 회원 10% 할인」 그대로 |
| 테스트 데이터에 맞춘 분기 · 상수 | 없음 | `catalog/pricing.py:16-22` 일반 정수식 |

## 지적

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | 없음 | 없음 |
| 참고 | `catalog/pricing.py:13` | 예전에는 설정에 없는 등급이면 KeyError, 지금은 `.get(tier, 0)`이라 정가. 등급은 `TIERS` 검증을 거치므로 실제 영향 없음 | 고칠 필요 없음 |
| 참고 | `catalog/shop_views.py:18` · `catalog/context_processors.py:13` | `show_member_price`는 등급 이름으로 정한다(기존 코드, P1 테스트가 지킴) | 조치 불필요 |
| 참고 | `notes/FEATURE_MAP.md` | `catalog/pricing.py`가 매핑에 반영됐는지 · `check.py all` 확인 | 메인에서 `check.py all` 확인함: 문제 1 회귀 7/7 · 재현 1/1, 문제 2 회귀 4/4 · 재현 3/3 · 그 밖 3/3 |
