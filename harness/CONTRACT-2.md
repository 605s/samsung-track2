# 문제 2 회원가 검증 기준 — 지킬 기능과 재현 테스트

- 검증 기준 = 고치기 전후에 바뀌면 안 되는 기능(회귀 테스트)과, 1단계(문제 재현)에서 본 문제를 재현하는 조건(재현 테스트)의 목록이다. 회귀 테스트가 「지킬 기능」 표를, 재현 테스트가 「재현 테스트」 표를 검사한다.
- 개선 요청서: `docs/request-2.md` · 업무 규칙: `docs/rules-2.md`(P1~P4 · 제약 사항)
- 테스트가 「맞다」고 볼 금액은 **업무 규칙으로 계산한 값**이다. 지금 화면에 나오는 금액을 베끼지 않는다(베끼면 버그까지 정답이 된다).
- 표의 번호(R4 · C1 …)는 「기능 한 줄 → 테스트(`test_r4_…`) → 검사 출력에서 그 기능의 한 줄」을 잇는 고리다. 사람은 기능 이름으로 읽는다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 문제 기록 · 재현 | 1단계 문제 재현 | Claude(재서 채우고 내가 승인) |
| 문제 기록 · 원인 분석 추천안, 영향 범위 표의 앞 세 칸 | 2단계 원인 · 범위 | Claude(내가 읽고 판단) |
| 지킬 기능 · 재현 테스트 표의 비어 있는 칸, 영향 범위 표의 마지막 칸, 비교표 | 3단계 기능 중심 테스트 | Claude(내가 쓰기 확인 창에서 확인) |

## 문제 기록

### 재현 — 1단계에 Claude가 재서 채운다(쓰기 확인 창에서 내가 보고 승인한다)

보낼 말: 교안 「1단계 문제 재현」 장의 측정 프롬프트를 내가 Claude 창에 보낸다. 측정 조건: 골드 등급, 호두 깜빠뉴(정가 4,350원) 2개.

| 화면 | 보인 금액·문구 |
|---|---|
| 목록(식빵·하드빵)의 골드 회원가 | 3,910원 |
| 상세 회원가 | 3,910원 |
| 장바구니 단가 / 합계 | 3,920원 / 7,840원 |
| 주문 완료 금액 | 7,820원 |
| 헤더 배너 문구 | 「골드 회원 10% 할인」 |

- 업무 규칙으로 계산한 회원가와 다른 화면: 장바구니 — 규칙대로면 단가 3,910원(4,350 × 90 ÷ 100 = 3,915 → 10원 미만 버림) · 합계 7,820원인데 3,920원 · 7,840원(반올림). 할인율을 15%로 덮어쓰면 설정 반영 화면 2/5(장바구니 · 주문 · 헤더 배너가 따라가지 않는다), 15%로 바꿀 곳 4곳(설정 1 + 화면 3)

### 원인 분석 추천안 — 2단계(원인 · 범위)에 분석이 끝나면 Claude가 채운다(내가 쓰기 확인 창에서 읽고 판단한다)

「함께 영향받는 화면」 = 바꿀 코드를 함께 쓰는 다른 화면이다(예: 문제 1에서는 상품 상세의 별점 · 홈의 종류 메뉴).

- 원인: 골드 회원가 계산이 화면마다 따로 적혀 있고 장바구니 · 주문 · 배너는 설정을 읽지 않는다. 장바구니(`catalog/shop_views.py:70`)는 `정가 × 0.9`를 10원 단위 **반올림**(ROUND_HALF_UP) → 4,350 × 0.9 = 3,915 → 3,920원(× 2 = 7,840원). 상세(`catalog/shop_views.py:17-19`)는 설정 10%로 4,350 × 90 ÷ 100 = 3,915 → 10원 미만 버림 → 3,910원. 주문(`catalog/shop_views.py:92`)은 `0.9` 하드코딩 + 버림이라 지금은 3,910원 × 2 = 7,820원이지만 설정을 따르지 않고, 배너(`templates/partials/header_extra.html:11`)는 「10%」를 글자로 적었다. 설정 참조는 2곳(`catalog/shop_views.py:17` · `catalog/templatetags/member.py:16`)으로 나뉘어 있다 → 15%로 바꿀 곳 4곳(설정 1 + 장바구니 · 주문 · 배너 3).
- 추천 방법과 이유: 공용 계산 모듈 하나(`catalog/pricing.py`)에 「등급의 할인율」(설정 `MEMBER_DISCOUNT_RATES`를 읽는 유일한 곳)과 「회원가 = 정가 × (100 − 할인율) ÷ 100, 10원 미만 버림」(정수 계산) 함수를 두고, 상세 · 장바구니 · 주문 뷰와 목록의 `member_price` 필터가 이 함수를 부르게 하며, 배너는 컨텍스트 프로세서가 넘기는 할인율로 그린다. 이유: 설정 참조 1곳 · 하드코딩 0곳(G2)이 되고 할인율을 바꾸면 다섯 화면이 함께 따라간다(G1). 10%에서 목록 · 상세 · 주문 값과 표시 형식은 그대로이고 장바구니만 규칙값 3,910원으로 바로잡힌다(C1). 각 뷰의 식만 상세처럼 맞추는 방법은 설정 참조가 4곳으로 늘고 뷰에 버림 규칙을 적어 제약 2를 어기므로 추천하지 않는다. 설정값(10%)은 바꾸지 않는다(제약 3).
- 수정 파일(이 파일만 수정 스킬이 고친다 — 경로만): `catalog/pricing.py` · `catalog/shop_views.py` · `catalog/templatetags/member.py` · `catalog/context_processors.py` · `templates/partials/header_extra.html`
- 건드리지 않을 파일: `bakery/settings.py`(할인율 설정값 — 제약 3) · `catalog/views.py` · `catalog/models.py` · `templates/base.html` · `templates/catalog/` 의 화면 템플릿(표시 형식 — 제약 4) · `catalog/templatetags/bakery_format.py` · `reservations/` · `templates/reservations/` · seed(`catalog/seeding.py` · `reservations/seeding.py`) · `bakery/diagnostics.py` · `harness/` · `docs/` · 테스트와 제공 테스트 도구
- 함께 영향받는 화면: 헤더 배너 템플릿(`templates/partials/header_extra.html`)은 `templates/base.html:57`에서 모든 화면이 그린다 — 홈 · 상품 목록 · 상품 상세 · 장바구니 · 주문 완료와 픽업 예약 화면(`templates/reservations/new.html:1` · `templates/reservations/done.html:1`, 문제 3 화면)까지. 같은 템플릿의 회원 등급 선택 폼도 함께 바뀌는 파일 안에 있다. 컨텍스트 프로세서(`catalog/context_processors.py:member`)는 모든 화면에 등급 · 장바구니 개수를 넘긴다(`bakery/settings.py:43`). 상품 목록(문제 1 화면)의 골드 회원가 칸이 `member_price` 필터를 쓴다(`templates/catalog/product_list.html:22`). 상품 상세는 같은 뷰(`catalog/shop_views.py:product_detail`)가 문제 1의 별점 · 리뷰(`templates/catalog/product_detail.html:21`)와 재고 · 재료도 그린다 — 문제 1 기능(F-CATALOG-005 · 006)과 공유.
- 영향 요약(한 문장 — 기능마다의 근거는 아래 「영향 범위」 표): 파일 5개(새 파일 1개 포함)를 바꾸면 상품 목록의 골드 회원가 칸, 상품 상세의 회원가(같은 화면의 별점 · 리뷰 포함), 장바구니의 단가 · 줄 금액 · 합계, 주문 완료의 단가 · 금액, 그리고 예약 화면까지 모든 화면의 헤더 배너 할인율 문구와 등급 선택이 영향을 받는다.
- 자세한 분석: `notes/analysis-2.md`

## 지킬 기능 (회귀 테스트: 고치기 전후 모두 통과)

데이터 · 금액 칸은 3단계(기능 중심 테스트)에 테스트 스킬이 채운다. 금액은 업무 규칙으로 계산한 값과 그 식이다.

| 번호 | 지킬 기능 (사람이 읽는 이름) | 확인할 화면과 입력 | 규칙으로 계산한 금액·문구 (식) |
|---|---|---|---|
| P1 | 일반 등급에는 모든 화면에서 정가가 보인다 | 목록 · 상세 · 장바구니 · 주문 완료 · 헤더 배너. ① 일반, 정가 4,350원 상품 1개 ② 같은 상품을 골드로(대조) ③ 일반, 정가 2,995원 상품 3개 | ① 4,350원(일반 할인율 0% → 정가 그대로), 배너 없음 ② 4,350 × 90 ÷ 100 = 3,915 → 3,910원(목록 · 상세 · 주문 — 장바구니는 C1) ③ 단가 2,995원 · 줄 금액 2,995 × 3 = 8,985원 · 합계 · 주문 금액 8,985원 · 배너 없음 |
| P2 | 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 | 골드, 목록 · 상세 · 장바구니 · 주문 완료의 단가. 정가 4,350원(버릴 끝자리 있음) · 5,000원(없음) | 4,350 × 90 ÷ 100 = 3,915 → 3,910원(목록 · 상세 · 주문 — 이 상품의 장바구니는 C1) / 5,000 × 90 ÷ 100 = 4,500 → 4,500원(목록 · 상세 · 장바구니 · 주문) |
| P3 | 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 | 골드 주문 완료 화면. ① 정가 4,350원(회원가 3,910원) 2개 ② ① + 정가 5,000원(회원가 4,500원) 1개 | ① 줄 금액 3,910 × 2 = 7,820원 · 주문 금액 7,820원 ② 줄 금액 7,820원 · 4,500 × 1 = 4,500원, 주문 금액 7,820 + 4,500 = 12,320원 (장바구니의 줄 금액 · 합계는 P1 ③과 C1이 본다) |
| P4 | 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 | 골드, 할인율 설정 10%(지금 값), 상세 화면의 헤더 배너와 회원가. 정가 4,350원 | 「골드 회원 10% 할인」 · 같은 화면 회원가 4,350 × 90 ÷ 100 = 3,915 → 3,910원 |

## 재현 테스트 (1단계의 문제를 재현: 고치기 전에는 실패가 정상, 고친 뒤 통과)

| 번호 | 문제 (한 줄) | 확인할 화면과 입력 | 통과 조건 |
|---|---|---|---|
| C1 | 장바구니 단가도 상세 화면의 회원가와 같다 | 골드, 정가 4,350원(호두 깜빠뉴) 2개: 상세 → 장바구니 → 주문 완료. 규칙값 단가 4,350 × 90 ÷ 100 = 3,915 → 3,910원, 줄 금액 · 합계 3,910 × 2 = 7,820원 | 골드, 호두 깜빠뉴 2개: 장바구니 단가 = 상세 회원가, 장바구니 합계 = 주문 금액 |
| G1 | 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 | 골드, 정가 4,350원 2개, 테스트 안에서만 골드 15%: 목록 · 상세 · 장바구니 · 주문 단가는 4,350 × 85 ÷ 100 = 3,697.5 → 3,690원, 헤더 배너는 「골드 회원 15% 할인」 | 테스트 안에서만 할인율을 15%로 덮어쓰고(`override_settings`) `follow_report()`로 다섯 곳 모두 따름(5/5) |
| G2 | 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 | 앱 코드 `catalog/` 의 `.py` · `templates/` 의 `.html`(tests · migrations 제외): `MEMBER_DISCOUNT_RATES` 접근 줄과 `0.9` · `10%` 글자 | `source_report()`: 설정 참조 1곳, 하드코딩 0곳 |

- C1은 지금 틀린 **알려진 버그**다. 지금 화면의 장바구니 단가를 정답으로 옮겨 적지 않는다.
- 설정 참조 = 앱 코드가 할인율 설정 `MEMBER_DISCOUNT_RATES`에 접근하는 곳이다. 하드코딩 = 앱 코드(`catalog/`의 `.py`, `templates/`의 `.html`)에 할인 숫자나 문구(`0.9`, `10%` 등)를 직접 적은 곳이다.

## 영향 범위 — 바꿀 코드가 영향을 주는 기능과 그 기능을 지키는 테스트

이번 수정이 어디까지 영향을 주는지를 **기능의 말로** 적는 표다. 왼쪽에서 오른쪽으로 읽는다: 무엇을 바꾸나 → 어느 기능이 영향을 받나 → 근거 → 그 기능을 어느 테스트가 지키나.

- 2단계(원인 · 범위): 원인 분석이 앞의 세 칸을 채운다. 바꿀 함수 · 템플릿마다 그것을 쓰는 곳을 검색해, 영향을 받는 기능을 화면의 말로 적는다. 「지킬 기능」 표에 있는 기능이면 번호를 괄호에 적고, 없으면 「새 기능」이라고 적는다.
- 3단계(기능 중심 테스트): 테스트 스킬이 마지막 칸을 채운다. 영향을 받는 기능마다 그 코드를 실행하는 테스트 번호를 적고, 테스트가 없는 기능은 이유를 적는다.
- 영향을 받는 기능이 내 체크리스트(`notes/keep-2.md`)에 없으면 ★ 줄로 더한다. 검사 출력은 이 표의 기능에 ★를 붙이고, 테스트가 없는 기능을 `[영향 범위]` 줄로 알린다.

| 바꿀 코드 (파일:함수) | 영향을 받는 기능 (어느 화면의 무엇) | 근거 (쓰는 곳 파일:줄) | 실행하는 테스트 |
|---|---|---|---|
| `catalog/pricing.py:할인율 · 회원가 함수`(새 파일) | 다섯 화면의 회원가 · 할인율이 설정 한 곳에서 나온다 — 설정 참조 1곳 · 하드코딩 0곳 (G2), 15%로 바꾸면 다섯 화면이 따른다 (G1) | `bakery/settings.py:69` (설정) · 지금 설정을 읽는 곳 `catalog/shop_views.py:17` · `catalog/templatetags/member.py:16` | G1 · G2 |
| `catalog/templatetags/member.py:member_price` | 상품 목록(문제 1 화면)의 「골드 회원가」 칸 — 일반 등급엔 칸이 없고 골드는 버림 값 (P1, P2, G1) | `templates/catalog/product_list.html:2` (`{% load member %}`) · `templates/catalog/product_list.html:22` | P1 · P2 · G1 |
| `catalog/shop_views.py:product_detail` | 상품 상세의 「회원가」 — 일반은 정가만, 골드는 버림 값 (P1, P2, G1) | `catalog/urls.py:9` · `catalog/shop_views.py:17-19` · `templates/catalog/product_detail.html:9` | P1 · P2 · P4 · C1 · G1 |
| `catalog/shop_views.py:product_detail` | 상품 상세의 리뷰 별점 · 리뷰 목록 · 매장 재고 · 재료 — 문제 1 기능과 공유 (새 기능 — 문제 1 R5 · F-CATALOG-005) | `catalog/shop_views.py:24-26` · `templates/catalog/product_detail.html:14` · `templates/catalog/product_detail.html:18` · `templates/catalog/product_detail.html:21-22` | 문제 2 테스트 없음(문제 1 테스트가 지킨다 — test_r5_rating_in_detail, T-CATALOG-005-FUNC-002). 문제 2의 P1 · P2 · P4 · C1 · G1도 같은 뷰로 상세 화면을 열지만 별점 글자는 보지 않는다 |
| `catalog/shop_views.py:cart_view` | 장바구니의 단가가 상세 회원가와 같다 (C1, P2, G1) | `catalog/urls.py:11` · `catalog/shop_views.py:68-70` · `templates/catalog/cart.html:13` | C1 · P2 · G1 |
| `catalog/shop_views.py:cart_view` | 장바구니의 줄 금액 = 단가 × 수량, 합계 = 줄 금액의 합 · 일반 등급은 정가 (P3, P1, C1) | `catalog/shop_views.py:71-74` · `templates/catalog/cart.html:15` · `templates/catalog/cart.html:20` | P1 · C1 (장바구니의 줄 금액 · 합계는 P1의 일반 2,995원 × 3과 C1의 골드 2개가 본다 — P3는 주문 완료 화면) |
| `catalog/shop_views.py:order_create` | 주문 완료의 단가 · 줄 금액 · 주문 금액(저장된 주문 금액 포함) — 일반은 정가, 골드는 버림 값, 장바구니 합계와 같다 (P1, P2, P3, C1, G1) | `catalog/urls.py:13-14` · `catalog/shop_views.py:91-99` · `templates/catalog/order_complete.html:12` · `templates/catalog/order_complete.html:14` · `templates/catalog/order_complete.html:19` | P1 · P2 · P3 · C1 · G1 |
| `catalog/context_processors.py:member` | 헤더 배너의 할인율 = 실제 적용 할인율 (P4, G1) | `bakery/settings.py:43` (모든 화면에 컨텍스트 전달) · `templates/partials/header_extra.html:11` | P4 · G1 |
| `catalog/context_processors.py:member` | 모든 화면의 등급 표시 · 회원가 칸 노출 여부 · 장바구니 개수 (새 기능 — 공용, F-COMMON-001) | `catalog/context_processors.py:8-13` · `templates/catalog/product_list.html:14` · `templates/catalog/cart.html:5` | P1 · P4 (등급에 따른 회원가 칸 · 배너 노출은 P1의 일반 등급 · P4의 골드가 본다. 장바구니 개수 글자를 확인하는 테스트는 없다 — 공용이라 모든 화면 테스트와 test_pages_open이 실행만 한다) |
| `templates/partials/header_extra.html` | 헤더 배너 「골드 회원 N% 할인」 — 홈 · 상품 목록 · 상품 상세 · 장바구니 · 주문 완료 · 픽업 예약(신청 · 완료) 모든 화면 (P4, G1, G2) | `templates/base.html:57` · `templates/catalog/home.html:1` · `templates/catalog/product_list.html:1` · `templates/catalog/product_detail.html:1` · `templates/catalog/cart.html:1` · `templates/catalog/order_complete.html:1` · `templates/reservations/new.html:1` · `templates/reservations/done.html:1` | P1 · P4 · G1 · G2 (P1은 일반 등급에 배너가 없음을 본다. 예약 화면의 배너는 문제 3 테스트가 화면을 열 때 실행만 한다) |
| `templates/partials/header_extra.html` | 머리글의 회원 등급 선택(일반 · 골드)과 적용 후 같은 화면으로 돌아오기 (새 기능) | `templates/partials/header_extra.html:2-10` · `catalog/urls.py:10` · `catalog/shop_views.py:31-37` | P1 · P2 · P3 · P4 · C1 · G1 (모든 테스트가 제공 도구 `set_tier`로 등급을 골라 302 이동을 확인한다. 돌아오는 곳이 「같은 화면」인지 따로 보는 테스트는 없다) |

## 비교표 — 규칙으로 계산한 값과 지금 코드가 낸 값 (3단계에 테스트를 돌린 뒤 Claude가 채운다)

회귀는 같아야 하고(지금 코드도 규칙을 지킨다), 재현은 지금 달라야 한다(4단계 수정에서 고칠 이번 문제다). 회귀인데 다르면 Claude가 멈추고 묻는다.

| 번호 | 규칙으로 계산한 값 | 지금 코드가 낸 값 | 같나 | 뜻 |
|---|---|---|---|---|
| P1 | 일반 4,350원 1개 → 목록 · 상세 · 장바구니 · 주문 4,350원, 배너 없음 / 골드 → 3,910원(목록 · 상세 · 주문) / 일반 2,995원 3개 → 단가 2,995원 · 줄 금액 · 합계 · 주문 금액 8,985원, 배너 없음 | 같은 값(회귀 통과) | 같다 | 지킬 기능 — 지금 코드도 규칙을 지킨다 |
| P2 | 골드 4,350원 → 3,910원(목록 · 상세 · 주문) / 5,000원 → 4,500원(목록 · 상세 · 장바구니 · 주문) | 같은 값(회귀 통과) | 같다 | 지킬 기능 — 지금 코드도 규칙을 지킨다 |
| P3 | 골드 주문 3,910원 × 2 → 줄 금액 7,820원 · 주문 금액 7,820원 / + 4,500원 × 1 → 주문 금액 12,320원 | 같은 값(회귀 통과) | 같다 | 지킬 기능 — 지금 코드도 규칙을 지킨다 |
| P4 | 「골드 회원 10% 할인」 · 상세 회원가 3,910원 | 「골드 회원 10% 할인」 · 3,910원(회귀 통과) | 같다 | 지킬 기능 — 지금 코드도 규칙을 지킨다 |
| C1 | 장바구니 단가 3,910원 = 상세 회원가 3,910원, 장바구니 합계 7,820원 = 주문 금액 7,820원 | 장바구니 단가 3,920원 · 상세 회원가 3,910원, 장바구니 합계 7,840원 · 주문 금액 7,820원 | 다르다 | 이번에 고칠 문제(장바구니가 반올림한다) |
| G1 | 15%: 목록 · 상세 · 장바구니 · 주문 3,690원, 배너 「골드 회원 15% 할인」 → 설정 반영 화면 5/5 | 설정 반영 화면 2/5 — 목록 O, 상세 O, 장바구니 X(3,920원), 주문 X(3,910원), 헤더 배너 X(골드 회원 10% 할인) | 다르다 | 이번에 고칠 문제(장바구니 · 주문 · 배너가 설정을 따르지 않는다) |
| G2 | 설정 참조 1곳 · 하드코딩 0곳 | 설정 참조 2곳(`catalog/shop_views.py:17` · `catalog/templatetags/member.py:16`) · 하드코딩 3곳(`catalog/shop_views.py:70` · `catalog/shop_views.py:92` · `templates/partials/header_extra.html:11`) | 다르다 | 이번에 고칠 문제(계산과 숫자가 화면마다 흩어져 있다) |

## 테스트 작성 규칙

- 테스트 파일: `catalog/tests/test_2_features.py`(회귀) · `catalog/tests/test_2_problem.py`(재현). 테스트 이름은 이 문서의 번호로 시작한다(`test_p2_…` · `test_c1_…` · `test_g1_…`).
- 제공 도구(고치지 않는다):
  - `catalog/tests/pricing_flow.py`: `screen_prices(client, slug, quantity, tier)` — 등급 선택 → 목록 → 상세 → 장바구니 → 주문을 따라 하고, 다섯 곳에 보이는 금액과 문구를 읽는다
  - `harness/problems/p2_member_price.py`: `follow_report(seen)`(할인율 15%일 때 다섯 곳이 따르는가), `source_report()`(설정 참조와 하드코딩 위치)
  - `catalog/tests/factories.py`: `make_category` · `make_product`

## 하지 말 것

- 베이스라인 커밋(`baseline-2` 태그) 뒤 테스트 · 검증 기준(「문제 기록」 절은 빼고) · 검증 도구 · seed 수정
