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

---

## 두 번째 리뷰 (code-review · mattpocock — 문제 2 담당 · baseline-2 → fixed-2)

**결론:** Standards · Spec 두 축 모두 필수 수정 없음. `check.py 2` — 회귀 4/4, 재현 3/3, 그 밖 3/3 통과. 바뀐 앱 파일 5개 = 「수정 파일」 목록.

### Standards

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | — | — |
| 참고 | catalog/pricing.py:13 | `.get(tier, 0)`은 모르는 등급을 정가로 조용히 처리(예전엔 KeyError). `set_tier`가 `TIERS`로 거르므로 해가 되는 경로 없음 | 그대로 둬도 됨 |
| 참고 | catalog/templatetags/member.py:9 | 절대 import, 다른 두 곳은 상대 import — 스타일 차이 | 선택 |
| 참고 (Middle Man) | catalog/templatetags/member.py:15-17 | 필터가 위임만 하지만 템플릿 필터 등록에 필요한 정당한 위임 | 없음 |
| 참고 (Duplicated Code, 기존) | catalog/shop_views.py:19 · catalog/context_processors.py | `show_member_price = tier != "basic"` 두 곳 — 이번 diff 전부터, 범위 밖 | 이번엔 조치 안 함 |

### Spec

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | P1(`if not rate: return price` — 없으면 2,995원이 2,990원이 됨) · P2 · P3 · P4 · 제약 1~4 · G1(3,690원) 모두 충족 | — |
| 참고 | catalog/pricing.py:21 | 운영팀이 15.5 같은 소수 할인율을 넣으면 금액이 float가 될 수 있다(추측, 명세 범위 밖) | 필요하면 운영 설정에서 정수로 정한다 |
| 참고 | — | 명세에 없는 추가 동작 없음. `member_discount_rate`는 P4에 필요한 최소 추가 | 없음 |

## 두 결론 나란히

| | 문제 2 | 문제 3 |
|---|---|---|
| review-diff | 필수 수정 없음 | 필수 수정 없음 |
| code-review Standards | 필수 0 · 참고 4 | 필수 0 · 참고 2 |
| code-review Spec | 필수 0 · 참고 2 | 필수 0 · 참고 3 |
