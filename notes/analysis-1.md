# 문제 1 원인 분석 — 상품 목록이 점점 느려진다

근거: `docs/request-1.md` · `docs/rules-1.md` · `notes/problems.md` · `harness/CONTRACT-1.md` 「문제 기록」(재현 표) · 아래 코드.
이 단계에서는 코드를 고치지 않았다.

## 1. 코드 따라가기 (요청 주소 → 뷰 → 템플릿 → 모델)

| 순서 | 위치 | 하는 일 | 쿼리 |
|---|---|---|---|
| 주소 | `catalog/urls.py:9` | `/products/` → `views.product_list` | — |
| 뷰 | `catalog/views.py:29` | `Product.objects.filter(is_active=True).order_by("category__display_order", "name")` — 관련 데이터를 미리 읽지 않는다 | 상품 1번 |
| 뷰 | `catalog/views.py:33` | `?category=` 가 있으면 `get_object_or_404(Category, …)` | 1번(종류를 고를 때만) |
| 뷰 | `catalog/views.py:9-13,37` | `category_nav()` — 종류 필터와 상품 수 | 1번 |
| 템플릿 | `templates/catalog/product_list.html:20` | `product.category.name` — 상품마다 종류를 다시 읽는다 | 상품마다 1번 |
| 템플릿 → 모델 | `product_list.html:23` → `catalog/models.py:51-57` `Product.ingredient_names` | `self.ingredients.order_by("name")` | 상품마다 1번 |
| 템플릿 → 모델 | `product_list.html:24` → `models.py:59-63` `Product.stock_total` | `self.stocks.filter(store__is_open=True).aggregate(Sum)` | 상품마다 1번 |
| 템플릿 → 모델 | `product_list.html:27` (두 번: `class` 조건과 본문) → `models.py:65-72` `Product.rating_summary` | 숨김 뺀 리뷰 `aggregate(Sum, Count)` — 속성이라 부를 때마다 다시 잰다 | 상품마다 2번 |

## 2. 원인 — 잰 숫자와 맞춰 보기

목록 한 줄을 그릴 때마다 쿼리 5번(종류 1 + 재료 1 + 재고 1 + 별점 2)이 나간다. 전형적인 N+1 쿼리다.

| 목록 | 계산 (고정 + 상품 수 × 5) | 잰 값 | 맞나 |
|---|---|---|---|
| 케이크 20개 | 3(상품 · 종류 필터 · 고른 종류) + 20 × 5 = 103 | 103 | 같다 |
| 식빵·하드빵 120개 | 3 + 120 × 5 = 603 | 603 | 같다 |
| 전체 600개 | 2(상품 · 종류 필터) + 600 × 5 = 3,002 | 3,002 | 같다 |

다른 후보(종류 필터 `category_nav`, 컨텍스트 프로세서 `catalog/context_processors.py`)는 쿼리가 고정이거나 없어서 상품 수에 비례하지 않는다 → 원인에서 뺀다.

## 3. 고칠 방법 두 가지

| | A. 뷰에서 한 번에 읽고, 모델 속성이 그 값을 쓴다 (추천) | B. 뷰에서 줄마다 값을 만들어 템플릿에 넘긴다 |
|---|---|---|
| 방법 | 뷰: `select_related("category")` · 재료를 이름순으로 `Prefetch` · 재고 합계와 보이는 리뷰의 합계·수를 **각각 서브쿼리**로 `annotate`. 모델: 세 속성이 미리 읽은 값이 있으면 그것을 쓰고, 없으면(상품 상세처럼 한 개만 볼 때) 지금처럼 조회한다. 형식(가나다순 3개 · 「외 N개」 · 품절 · ROUND_HALF_UP)은 한 곳(모델)에 그대로 둔다 | 뷰에서 재료 문자열 · 재고 · 별점 문자열을 계산해 dict로 넘기고 템플릿이 그 키를 읽는다 |
| 바꾸는 파일 | 2개: `catalog/views.py` · `catalog/models.py` | 3개: `catalog/views.py` · `templates/catalog/product_list.html` · (형식 계산을 옮기면) `catalog/models.py` |
| 화면 값 | 그대로(템플릿을 안 바꾸고, 형식 코드도 그대로) | 형식 계산이 두 곳(목록 · 상세)으로 갈라져 어긋날 위험 |
| 예상 쿼리 | 고정 3~4번(상품+종류+재고+별점 1번, 재료 1번, 종류 필터 1번, 고른 종류 1번) | 같다 |

→ **A를 추천한다.** 바꾸는 파일이 적고, 화면 형식 규칙(R3 · R4 · R5)이 모델 한 곳에 남아 목록과 상세가 같은 값을 낸다.

주의할 점(수정 때 지킬 것):
- 재고와 리뷰를 **한 쿼리에서 JOIN해 합치면** 행이 서로 곱해져 값이 부풀려진다(재고 합계 × 리뷰 수). 그래서 각각 서브쿼리로 잰다.
- 재료를 미리 읽을 때 **이름순 정렬을 빠뜨리지 않는다**(R3).
- 휴업 매장 재고는 빼고(R4), 숨김 리뷰는 뺀다(R5). 반올림은 지금처럼 `Decimal` + `ROUND_HALF_UP`(Python `round` 금지).
- 페이지 나누기(제약 1) · 화면 캐시(제약 2, R7) 금지 — 요청마다 새로 조회한다.

## 4. 범위

- 수정 파일: `catalog/views.py` · `catalog/models.py`
- 건드리지 않을 파일: `templates/catalog/product_list.html`(값을 읽는 이름이 그대로라 바꿀 필요 없음) · `catalog/shop_views.py`(상세 화면 뷰) · `templates/catalog/product_detail.html` · `catalog/context_processors.py` · `catalog/templatetags/` · 회원가 관련 코드(요청 2) · `reservations/`(요청 3) · seed · `bakery/diagnostics.py` · `harness/` · `docs/`
- 함께 영향받는 화면: 상품 상세 `/products/<slug>/` — 리뷰 머리의 별점이 같은 `Product.rating_summary`를 쓴다(`templates/catalog/product_detail.html:21`).
- 영향 요약: 파일 2개를 바꾸면 상품 목록의 나열 · 재료 · 재고 · 별점 칸과 상품 상세의 별점이 영향을 받는다.

## 5. 영향을 받는 기능 (지킬 기능 후보)

| 바꿀 코드 | 영향을 받는 기능 | 근거 |
|---|---|---|
| `models.py:Product.ingredient_names` | 상품 목록의 「주요 재료」 칸 (R3) | `product_list.html:23` |
| `models.py:Product.stock_total` | 상품 목록의 「재고」 칸과 「품절」 표시 (R4) | `product_list.html:24-25` |
| `models.py:Product.rating_summary` | 상품 목록의 「평균 별점」 칸 (R5) | `product_list.html:27` |
| `models.py:Product.rating_summary` | 상품 상세의 리뷰 머리에 보이는 별점 (R5) — 화면만 봐서는 모르는 기능 | `product_detail.html:21` |
| `views.py:product_list` | 목록에 판매 중인 상품만 나온다 (R1) | `views.py:29` |
| `views.py:product_list` | 종류 순서 · 상품명 가나다순 나열 (R2) | `views.py:29` |
| `views.py:product_list` | 상품명을 누르면 그 상품의 상세로 간다 (R6) | `product_list.html:19` |
| `views.py:product_list` | 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다 (R7) | `views.py:27-40` 요청마다 조회 |

체크리스트(`notes/keep-1.md`)에는 지금 예시 한 줄(품절)만 있다. 위 기능 모두, 특히 **상품 상세의 별점**을 체크리스트에 ★로 더해야 한다.
