# 문제 2 원인 분석 — 골드 회원 금액이 화면마다 다르다

(문제 2 담당 서브에이전트가 analyze-cause 절차로 분석하고, 메인 대화가 보고를 받아 적었다.)

- 측정: `.venv/bin/python harness/measure.py 2 --label analysis` → `harness/results/2/measure-analysis.json`
- 조건: 골드 등급, 호두 깜빠뉴(정가 4,350원) 2개, 할인율 설정 `MEMBER_DISCOUNT_RATES = {"basic": 0, "gold": 10}` (`bakery/settings.py:69`)

| 화면 | 지금(10%) | 15%로 덮어썼을 때 | 규칙값(15%) |
|---|---|---|---|
| 목록 골드 회원가 | 3,910원 | 3,690원 O | 3,690원 |
| 상세 회원가 | 3,910원 | 3,690원 O | 3,690원 |
| 장바구니 단가 / 합계 | 3,920원 / 7,840원 | 3,920원 X | 3,690원 |
| 주문 완료 (단가 / 금액) | 3,910원 / 7,820원 | 3,910원 X | 3,690원 |
| 헤더 배너 | 골드 회원 10% 할인 | 골드 회원 10% 할인 X | 골드 회원 15% 할인 |

- 설정 반영 화면 2/5, 설정 참조 2곳(`catalog/shop_views.py:17`, `catalog/templatetags/member.py:16`), 하드코딩 3곳(`catalog/shop_views.py:70`, `catalog/shop_views.py:92`, `templates/partials/header_extra.html:11`)

## 1. 코드 따라가기 (주소 → 뷰 → 템플릿 → 공용 함수)

| 단계 | 화면 / 코드 | 하는 일 | 근거 |
|---|---|---|---|
| 1 | `/products/` → `catalog/views.py:product_list` → `product_list.html` | 골드 회원가 칸을 템플릿 필터 `member_price`로 계산 | `catalog/urls.py:8` · `templates/catalog/product_list.html:2,22` |
| 2 | 필터 `catalog/templatetags/member.py:member_price` | 설정을 읽고 `정가 × (100 − 할인율) // 100`, 10원 미만 버림 | `catalog/templatetags/member.py:14-18` |
| 3 | `/products/<slug>/` → `catalog/shop_views.py:product_detail` | 설정을 **따로 한 번 더** 읽고 같은 식을 뷰 안에 다시 적음(버림) | `catalog/urls.py:9` · `catalog/shop_views.py:16-19` · `templates/catalog/product_detail.html:9` |
| 4 | `/cart/` → `catalog/shop_views.py:cart_view` | 설정을 읽지 않음. `tier == "gold"`이면 `Decimal(price * 0.9)`를 10원 단위 **반올림**(ROUND_HALF_UP) | `catalog/urls.py:11` · `catalog/shop_views.py:68-70` · `templates/catalog/cart.html:13,15,20` |
| 5 | `/order/` → `catalog/shop_views.py:order_create` | 설정을 읽지 않음. `int(price * 0.9) // 10 * 10`(버림)으로 단가 · 줄 금액 · 합계 저장 | `catalog/urls.py:13` · `catalog/shop_views.py:91-99` |
| 6 | `/order/<번호>/` → `catalog/shop_views.py:order_complete` | 저장된 단가 · 줄 금액 · 합계를 그대로 보임 | `catalog/urls.py:14` · `catalog/shop_views.py:104-106` · `templates/catalog/order_complete.html:12,14,19` |
| 7 | 모든 화면 → `templates/base.html:57` → `templates/partials/header_extra.html` | 배너 문구 「골드 회원 10% 할인」을 글자로 적음 | `templates/partials/header_extra.html:11` |
| 8 | 컨텍스트 프로세서 `catalog/context_processors.py:member` | 모든 화면에 등급 · 회원가 칸 노출 · 장바구니 개수를 넘김(할인율은 넘기지 않음) | `bakery/settings.py:43` · `catalog/context_processors.py:6-13` |

## 2. 원인과 계산 확인 (3,910원 / 3,920원)

- 상세: `4350 * (100 - 10) // 100 = 3915` → `3915 - 3915 % 10 = 3910` → **3,910원** (`catalog/shop_views.py:18-19`)
- 장바구니: `4350 * 0.9 = 3915.0` → `Decimal("3915").quantize(Decimal("1E1"), ROUND_HALF_UP) = 3920` → **3,920원**, × 2 = **7,840원** (`catalog/shop_views.py:70`, 73-74)
- 주문: `int(4350 * 0.9) // 10 * 10 = 3910` → 3,910원 × 2 = **7,820원** (`catalog/shop_views.py:92`)
- 원인: 장바구니가 설정 대신 하드코딩 `0.9`를 쓰고 끝자리를 반올림한다. 그리고 회원가 계산이 화면마다 따로 적혀 있다.
- 걸러낸 후보: 목록 필터는 3,910원으로 상세와 같다. 주문은 10%에서 규칙과 같다(다만 15%에서 따라가지 않아 G1의 원인). 표시 필터 `won`(`catalog/templatetags/bakery_format.py:9-12`)은 형식만 바꾼다.

## 3. 할인율을 15%로 바꾸려면 지금 코드로 몇 곳을 고치나

**4곳** (측정 출력 「15%로 바꿀 곳: 4곳」과 같다)

1. `bakery/settings.py:69` 설정값
2. `catalog/shop_views.py:70` 장바구니의 `0.9`
3. `catalog/shop_views.py:92` 주문의 `0.9`
4. `templates/partials/header_extra.html:11` 배너의 「10%」

목록 · 상세는 설정을 따라가지만 설정 참조가 2곳, 버림 규칙도 2곳에 중복돼 G2(설정 참조 1곳)를 지키지 못한다.

## 4. 고칠 방법 두 가지

| | 방법 A — 각 뷰의 식을 상세처럼 맞추기 | 방법 B — 공용 계산 모듈 하나 (추천) |
|---|---|---|
| 방법 | `cart_view` · `order_create`에도 설정을 읽는 버림 식을 복사하고, 배너에 할인율을 넘긴다 | `catalog/pricing.py`에 「등급의 할인율」(설정을 읽는 유일한 곳)과 「회원가(정수 계산, 10원 미만 버림)」 함수를 둔다. 상세 · 장바구니 · 주문 뷰와 목록 필터가 이 함수를 부르고, 컨텍스트 프로세서가 할인율을 넘겨 배너가 `{{ 할인율 }}%`로 그린다 |
| 바꾸는 파일 | 3개 | 5개(`catalog/pricing.py` 새 파일 포함) |
| 화면 값(10%) | 장바구니만 3,910원 / 7,820원으로 바로잡힘 | 같음 |
| G1 | 5/5 | 5/5 |
| G2 | **실패** — 설정 참조 4곳 | 통과 — 설정 참조 1곳, 하드코딩 0 |
| 위험 | 제약 1 · 2 위반, 다시 어긋날 수 있음 | 공용 함수라 다섯 화면과 예약 화면 배너가 함께 영향 |

추천은 **방법 B**. 주의점: 부동소수 `0.9` 대신 정수식 사용(15%일 때 3,697.5 → 3,690원) · 설정값 그대로(제약 3) · 뷰와 템플릿에 `0.9` · `10%` · 버림 식 금지 · `|won`과 화면 템플릿 유지(제약 4) · 배너 「골드 회원 N% 할인」 형식 유지 · 일반 등급은 할인율 0 → 정가(P1) · 주문은 장바구니와 같은 함수(C1).

## 5. 범위

- 수정 파일: `catalog/pricing.py` · `catalog/shop_views.py` · `catalog/templatetags/member.py` · `catalog/context_processors.py` · `templates/partials/header_extra.html`
- 건드리지 않을 파일: `bakery/settings.py`(제약 3) · `catalog/views.py` · `catalog/models.py`(문제 1) · `templates/base.html` · `templates/catalog/*.html`(제약 4) · `catalog/templatetags/bakery_format.py` · `reservations/` · `templates/reservations/`(문제 3) · seed · `bakery/diagnostics.py` · `harness/` · `docs/` · 테스트와 제공 테스트 도구
- 함께 영향받는 화면: 헤더 배너 템플릿은 `templates/base.html:57`로 **모든 화면**(홈 · 목록 · 상세 · 장바구니 · 주문 완료 · 픽업 예약 신청 · 완료)이 그린다. 같은 템플릿에 회원 등급 선택 폼이 있다. 상품 목록(문제 1 화면)의 골드 회원가 칸이 `member_price` 필터를 쓴다. 상품 상세 뷰는 문제 1의 별점 · 리뷰 · 재고 · 재료도 그린다.

## 6. 영향을 받는 기능

| 바꿀 코드 | 영향을 받는 기능 | 근거 |
|---|---|---|
| `catalog/pricing.py` (새 파일) | 회원가 · 할인율이 설정 한 곳에서 나온다 (G2), 15%로 바꾸면 다섯 화면이 따른다 (G1) | `bakery/settings.py:69` · `catalog/shop_views.py:17` · `catalog/templatetags/member.py:16` |
| `catalog/templatetags/member.py:member_price` | 상품 목록의 골드 회원가 칸 (P1, P2, G1) | `templates/catalog/product_list.html:2,22` |
| `catalog/shop_views.py:product_detail` | 상품 상세 회원가 (P1, P2, G1) | `catalog/shop_views.py:17-19` · `templates/catalog/product_detail.html:9` |
| `catalog/shop_views.py:product_detail` | 상세의 별점 · 리뷰 · 재고 · 재료 — 문제 1과 공유 (새 기능 — F-CATALOG-005) | `catalog/shop_views.py:24-26` · `templates/catalog/product_detail.html:14,18,21-22` |
| `catalog/shop_views.py:cart_view` | 장바구니 단가 = 상세 회원가 (C1, P2, G1) | `catalog/shop_views.py:68-70` · `templates/catalog/cart.html:13` |
| `catalog/shop_views.py:cart_view` | 줄 금액 · 합계, 일반 등급은 정가 (P3, P1, C1) | `catalog/shop_views.py:71-74` · `templates/catalog/cart.html:15,20` |
| `catalog/shop_views.py:order_create` | 주문 완료 단가 · 금액 (P1, P2, P3, C1, G1) | `catalog/shop_views.py:91-99` · `templates/catalog/order_complete.html:12,14,19` |
| `catalog/context_processors.py:member` | 헤더 배너 할인율 = 적용 할인율 (P4, G1) | `bakery/settings.py:43` · `templates/partials/header_extra.html:11` |
| `catalog/context_processors.py:member` | 모든 화면의 등급 표시 · 회원가 칸 노출 · 장바구니 개수 (새 기능 — 공용, F-COMMON-001) | `catalog/context_processors.py:8-13` |
| `templates/partials/header_extra.html` | 헤더 배너 「골드 회원 N% 할인」 — 예약 화면 포함 모든 화면 (P4, G1, G2) | `templates/base.html:57` |
| `templates/partials/header_extra.html` | 머리글의 회원 등급 선택 (새 기능) | `templates/partials/header_extra.html:2-10` · `catalog/shop_views.py:31-37` |

## 7. 문제 3과의 충돌 점검 (메인 대화)

| 확인 | 문제 2 | 문제 3 | 결과 |
|---|---|---|---|
| 수정 파일이 겹치나 | catalog 4개 + `templates/partials/header_extra.html` | `reservations/views.py` | 겹치지 않음 |
| 한쪽 수정이 다른 쪽 화면에 닿나 | 헤더 배너(공용)를 예약 화면도 그린다 | catalog 화면에 닿지 않음 | 예약 화면의 배너 글자만 영향 — 문제 3 테스트는 안내 문구 · 저장 수만 본다 |
| 결론 | 먼저 고친다 → `fixed-2` | `--base fixed-2`로 검사 | 순서 2 → 3 |
