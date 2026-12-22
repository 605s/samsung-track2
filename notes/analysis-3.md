# 문제 3 원인 분석 — 받으면 안 되는 픽업 예약이 들어온다

(문제 3 담당 서브에이전트가 analyze-cause 절차로 분석하고, 메인 대화가 보고를 받아 적었다.)

- 자료: docs/request-3.md · docs/rules-3.md(RP1~RP6, 제약 1~3, E1~E9) · notes/problems.md 「요청 3」 · harness/CONTRACT-3.md 「문제 기록 · 재현」
- 측정: `.venv/bin/python harness/measure.py 3 --label analysis` → 규칙과 같은 경우 2/5 (1단계 재현과 같다)
  - 다름: C1 월요일 픽업 → 「예약 완료: 확인 번호 P00001」
  - 다름: C1 일요일 픽업 → 「선택한 날(월요일)은 본점 휴무일입니다.」
  - 다름: C2 같은 날 다른 시각 10 + 3 > 12 → 「예약 완료: 확인 번호 P00002」
  - 같음: C2 10 + 2 = 12 → 예약 완료 · 다른 날 예약은 세지 않음 → 예약 완료
- 처리한 코드(디버그 줄): `reservations.views.reservation_new`

## 1. 코드 따라가기 (주소 → 뷰 → 템플릿 → 모델 · 공용 함수)

| 단계 | 하는 일 | 근거 |
|---|---|---|
| 주소 | `/reservations/` → reservations.urls | bakery/urls.py:5 |
| 주소 | `new/` → `views.reservation_new` (이 뷰를 쓰는 곳은 여기 하나뿐) | reservations/urls.py:8 |
| 뷰 · GET | 매장 · 상품 목록, 기본값(내일 11:00 · 1개), 예약 현황 표를 그린다 | reservations/views.py:20-27 |
| 뷰 · 입력 해석 | 매장 · 상품 · 수량 · 날짜 · 시각을 읽고, 틀리면 400과 안내 | reservations/views.py:30-39 |
| 뷰 · 픽업 시각 | `pickup_at = make_aware(combine(date, time))` — 서울 시각(USE_TZ=True, Asia/Seoul) | reservations/views.py:42 · bakery/settings.py:59,61 |
| 뷰 · RP5 수량 | 1~10이 아니면 안내 | reservations/views.py:47-48 |
| 뷰 · RP4 날짜 범위 | 오늘~7일 뒤가 아니면 안내 | reservations/views.py:49-50 |
| 뷰 · RP1 휴무 | **`int(pickup_date.strftime("%w")) == setting.closed_weekday`** → 안내의 요일 이름은 `WEEKDAYS[setting.closed_weekday]` | reservations/views.py:51-52 |
| 뷰 · RP2 영업시간 | 여는 시각 ~ 마감 30분 전 밖이면 안내 | reservations/views.py:54-59 |
| 뷰 · RP3 2시간 | 지금 + 2시간보다 이르면 안내 | reservations/views.py:60-61 |
| 뷰 · RP6 한도 | 한도 = DailyCapacity(없으면 20). **`already = Reservation.filter(store, product, pickup_at=pickup_at)` 합계** → already + 수량 > 한도면 「남은 수량」 안내 | reservations/views.py:63-70 |
| 뷰 · 거절 | 안내 하나를 보이고 아무것도 저장하지 않는다 | reservations/views.py:72-75 |
| 뷰 · 저장 | 예약 1건 + 매장 알림 1건 저장, done.html | reservations/views.py:78-84 |
| 템플릿 | new.html: 안내 `#result-message` · 폼 · 예약 현황 표 include | templates/reservations/new.html:5,23 |
| 템플릿 | done.html: 「예약 완료: 확인 번호 …」 · 예약 현황 표 | templates/reservations/done.html:5,11 |
| 공용 함수 | `daily_status()`: 예약을 서울 날짜로 묶어 합계 · 한도 · 「한도 초과」(표시만, 판단 안 함) | reservations/status.py:15-40 · templates/reservations/_status.html:12 |
| 모델 | `PickupSetting.closed_weekday` = 0=월요일 … 6=일요일, 표시 `label`도 같은 규약 | reservations/models.py:9,14,18 |
| seed | 본점 휴무 0(월), 본점 호두 깜빠뉴 한도 12 | reservations/seeding.py:11-13,23 |

## 2. 원인 두 곳 — 1단계 결과 세 가지를 코드로 설명

### 원인 ① 휴무 요일 — reservations/views.py:51

`strftime("%w")`는 0=일요일, 1=월요일 … 6=토요일인데, `closed_weekday`는 0=월요일 … 6=일요일이다(models.py:9,14 · seeding.py:11 · RP1). 요일이 하루씩 어긋난다.

| 날짜 | strftime %w | weekday() |
|---|---|---|
| 2026-12-07(월) | 1 | 0 |
| 2026-12-06(일) | 0 | 6 |
| 2026-12-02(수) | 3 | 2 |

- 결과 1. 월요일 12-07 11:00, 2개 → %w=1 ≠ 0이라 휴무를 통과하고, RP2 · RP3 · RP6도 통과해 **예약 완료 P00001**.
- 결과 2. 일요일 12-06 11:00, 2개 → %w=0 == 0이라 휴무로 걸린다. 요일 이름은 설정값으로 찍어(`WEEKDAYS[0]` = 「월」, views.py:52) **「선택한 날(월요일)은 본점 휴무일입니다.」**.
- %w를 쓰는 곳은 views.py:51 하나뿐이다(models.label · status.py:30의 `weekday()` · seed는 모두 0=월 규약).

### 원인 ② 하루 한도 — reservations/views.py:66

합계 조건이 `pickup_at=pickup_at`이라 **픽업 시각이 정확히 같은 예약**만 더한다. RP6은 「그날 하루」 합계를 요구한다.

- 결과 3. 12-02 11:00에 10개가 있을 때 12:00에 3개 → 같은 시각 예약이 없어 already = 0, 0 + 3 ≤ 12 → **예약 완료 P00002**. 사람이 본 20개(11:00 10개 + 12:00 10개)도 같은 원리다. 예약 현황 표는 서울 날짜로 묶어(status.py:25) 20 > 12를 「한도 초과」로 보인다.
- 「같음」 두 경우: 10 + 2 = 12는 코드가 already를 0으로 보고 받아 우연히 같다. 다른 날 예약은 규칙으로도 세지 않는다. 같은 시각에 몰린 예약(RP6)은 지금도 제대로 거절한다.

### 뺀 후보

| 후보 | 뺀 이유 |
|---|---|
| 판단 순서(제약 1) | 47~70줄 if/elif 순서가 RP5 → RP4 → RP1 → RP2 → RP3 → RP6으로 규칙과 같다 |
| 시간대(UTC 저장) | 휴무 판단은 입력 날짜를 그대로 쓴다. 시간대로는 일요일이 「월요일」 안내로 거절되는 것을 설명 못 한다 |
| 한도 설정값 | DailyCapacity(본점 · 호두 12)를 제대로 읽는다(views.py:63-64) |
| status.py | 표시 전용, 판단하지 않는다(status.py:3) |

## 3. 두 증상은 한 원인인가

**서로 다른 원인이다.** 고칠 줄이 두 곳(51, 66)이고 하나만 고치면 다른 증상은 남는다. 휴무는 요일 번호 규약(0=일 vs 0=월), 한도는 합계의 묶음 단위(시각 vs 날짜)가 틀렸다. 둘 다 `reservation_new`의 판단 사슬 안이라 수정 파일은 하나다.

## 4. 고칠 방법 두 가지

| | 방법 A (추천) | 방법 B |
|---|---|---|
| 방법 | views.py 두 줄: 51줄 → `pickup_date.weekday() == setting.closed_weekday`, 66줄 → `pickup_at__date=pickup_date` | 휴무: 데이터 규약을 %w(0=일)로 바꾼다(seed · models.label · status · 기존 데이터 + views). 한도: 서울 하루 범위 `__gte` / `__lt` |
| 바꾸는 파일 | reservations/views.py 1개 | 휴무 쪽 4개 이상 + 데이터 |
| 화면 값 | 안내 문구 · 숫자 · 우선순위 · 저장/알림 그대로, 「월요일 휴무」 표시 그대로 | 매장 목록의 「○요일 휴무」와 예약 현황 날짜 표시가 흔들린다 |
| 위험 | `__date`는 USE_TZ라 Asia/Seoul로 바꿔 비교한다(SQL `django_datetime_cast_date(pickup_at, Asia/Seoul, UTC)`) — status.py와 같은 서울 날짜 기준 | seed는 고치지 않는 파일이고, 규칙 숫자의 뜻(0=월요일)을 바꿔 제약 3 위반 소지 → 휴무 쪽 B는 추천하지 않는다. 한도 쪽 B는 A와 결과가 같은 대안 |

주의점: if/elif 순서 유지(제약 1) · 안내 문구와 `WEEKDAYS[setting.closed_weekday]` 유지(제약 3) · 저장 · 알림(78~83줄) 유지(제약 2) · 한도 합계는 UTC가 아니라 서울 날짜로(08:00 서울 = UTC 전날) · 테스트 데이터에 맞춘 분기 · 상수 금지.

## 5. 범위

- 수정 파일: reservations/views.py
- 건드리지 않을 파일: reservations/models.py · status.py · seeding.py · templates/reservations/(new · done · _status) · bakery/settings.py(RESERVATION_*) · templates/base.html · catalog/ 전체(요청 1 · 2) · harness/ · reservations/tests/flow.py
- 함께 영향받는 화면: `reservation_new`를 쓰는 곳은 reservations/urls.py:8 하나뿐. 같은 뷰가 그리는 예약 완료 화면(done.html)과, 두 화면 아래 「예약 현황」 표(코드는 그대로지만 받아지는 예약이 달라져 합계 · 「한도 초과」 표시가 달라진다).
- 영향 요약: 파일 1개(reservations/views.py)를 바꾸면 픽업 예약 화면의 휴무 요일 · 하루 한도 판단과, 같은 판단 사슬을 지나는 영업시간 · 2시간 규칙 · 안내 우선순위 · 예약 저장과 매장 알림이 영향을 받는다.

## 6. 영향을 받는 기능

| 바꿀 코드 | 영향을 받는 기능 | 근거 |
|---|---|---|
| views.py:reservation_new 휴무 판단(51) | 휴무 요일은 거절, 휴무가 아닌 요일(일요일 포함)은 받는다 (C1) | views.py:51-52 · models.py:9,14 · seeding.py:11 |
| 〃 | 영업시간 안, 마감 30분 전까지 (RP2) — 휴무 판단 다음 분기 | views.py:53-59 |
| 〃 | 지금부터 2시간 뒤부터 (RP3) | views.py:60-61 |
| 판단 사슬(47~70) | 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 (PRIO) | views.py:46-70 · new.html:5 |
| 판단 사슬(47~50) | 한 번에 1~10개 (RP5) · 오늘부터 7일 이내 (RP4) | views.py:47-50 |
| 한도 합계(63~70) | 같은 시각에 몰린 예약의 한도 (RP6) · 다른 시각 같은 날 (C2) | views.py:63-70 · models.py:21-26 · settings.py:76 |
| 저장과 알림(72~84) | 규칙을 지킨 예약은 받고 예약 1건 + 알림 1건 저장, 거절은 저장 0 (OK) | views.py:72-84 · done.html:5 |
| (코드 그대로, 데이터 변화) | 「예약 현황」 표의 날짜별 합계 · 「한도 초과」 표시 (새 기능) | views.py:26,38,74,84 → status.py:15-40 · _status.html:12 |

체크리스트(notes/keep-3.md)에는 RP2 예시만 있다 — OK · RP3 · RP4 · RP5 · RP6 · PRIO를 더해야 한다.
