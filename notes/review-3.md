# 문제 3 코드 리뷰 (review-diff · fixed-2 → HEAD)

## 결론
필수 수정 없음. 바뀐 앱 파일은 수정 파일 `reservations/views.py` 하나, 두 줄(51 · 66)뿐이다. 회귀 7/7, 재현 2/2 통과, 제약 1~3 지킴.

## 확인 결과

| 확인 항목 | 결과 | 근거 |
|---|---|---|
| 범위: 「수정 파일」만 바뀌었나 | 지킴 | `git diff fixed-2 HEAD --stat`: `notes/review-2.md`(노트) · `reservations/views.py | 4 ++--` |
| 범위: 테스트 · harness · 제공 도구 · seed · diagnostics · docs 그대로 | 그대로 | `git diff baseline-3 HEAD --stat -- harness reservations/tests catalog/tests … docs` 출력 없음 |
| 원인 ① 휴무 요일 | 고침 | `reservations/views.py:51` `strftime("%w")` → `pickup_date.weekday()` — 0=월요일 규약(RP1) · `status.py:30`과 같음 |
| 원인 ② 하루 한도 | 고침 | `reservations/views.py:66` `pickup_at=pickup_at` → `pickup_at__date=pickup_date` — USE_TZ · Asia/Seoul이라 서울 날짜, `status.py:25`와 같은 묶음 |
| 기능 유지 | 모두 통과 | `[영향 범위] 바꿀 코드 8곳 → 영향을 받는 기능 9개 · 그중 테스트가 없는 기능 0개` · `[회귀 테스트] 7개 중 7개 통과` |
| 요청 완료 | 채움 | `[재현 테스트] 2개 중 2개 통과` |
| 제약 1 · 2 · 3 | 지킴 | if/elif 순서 · 저장/알림(72-84) · 문구 줄과 `settings.py:72-76` 바뀌지 않음 |
| 테스트 값에 맞춘 분기 · 상수 | 없음 | 두 줄 모두 일반식 |
| 그 밖 | 통과 | `[그 밖의 테스트] test_3_ids.py — 3개 중 3개 통과` |

## 지적

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | 없음 | 없음 |
| 참고 | `reservations/views.py:66` | 서울 08:00(UTC 전날) 픽업이 같은 날 합계에 드는지는 테스트로 직접 확인하지 않았다(코드는 `__date`가 현재 시간대로 바꿔 비교하므로 맞게 동작 — 추측) | 다음 기회에 keep-3.md에 「08:00 픽업도 같은 날 합계에 든다」를 더할지 사람이 정한다 |
| 참고 | CONTRACT-3 「영향 범위」 마지막 행 | 「예약 현황」 표 값은 읽는 테스트가 없다(새 기능) | 체크리스트에 더할지 사람이 판단 |

---

## 두 번째 리뷰 (code-review · mattpocock — 문제 3 담당 · fixed-2 → HEAD)

**결론:** 두 축 모두 필수 수정 없음. 바뀐 앱 코드는 `reservations/views.py` 두 줄(51 · 66)뿐이고 RP1 · RP6, E1~E9, 제약 1~3과 CLAUDE.md 규칙을 지킨다.

- 근거: `check.py 3` — `[회귀 테스트] 7개 중 7개 통과` · `[재현 테스트] 2개 중 2개 통과` · `[그 밖의 테스트] test_3_ids.py — 3개 중 3개 통과`
- 시간대: 생성 SQL `WHERE django_datetime_cast_date("pickup_at", Asia/Seoul, UTC) = 2026-12-02` — 서울 날짜로 비교한다(08:00 서울 = UTC 전날 23:00도 같은 날로 묶임).

### Standards

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | — | — |
| 참고 | reservations/views.py:66 | 줄이 길고 `already` 이름이 모호하다(수정 전부터 있던 모양). 원인에 직접 관련된 조건 하나만 바꾼 것이 규칙에 맞다 | 고치지 않는다 |
| 참고 | 범위 전체 | 바뀐 앱 파일은 수정 파일 하나, 테스트 데이터에 맞춘 분기 · 상수 없음 | 없음 |

### Spec

| 구분 | 파일:줄 | 내용 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | — | — |
| 참고 | reservations/views.py:51 | `weekday()`(0=월)로 `closed_weekday` 규약과 맞아 E2 · E3 충족, 문구 그대로(제약 3) | 없음 |
| 참고 | reservations/views.py:66 | 서울 날짜 합계로 RP6 · E8 · E9 충족 | 없음 |
| 참고 | reservations/views.py:47-70, 78-83 | 판단 순서 · 문구 · 숫자 · 저장/알림 그대로(제약 1 · 2 · 3), scope creep 없음 | 없음 |
