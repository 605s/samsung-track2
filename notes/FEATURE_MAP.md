# 기능–코드–테스트 매핑

파일을 고치면 이 표에서 그 파일이 들어 있는 행을 찾아, 그 기능의 테스트만 먼저 돌린다(CLAUDE.md 「공통 규칙」 테스트 선별).
「공용」이 붙은 코드는 모든 화면이 실행한다 — 그 파일이 바뀌면 전체를 돌린다. 끝엔 늘 `check.py all`.

- 한 행 = 기능 하나. 칸: 기능 ID | 기능 | 코드(파일:함수) | 테스트(테스트 ID → 이름) | 검증 기준(문제 번호 · 번호)
- 테스트 칸이 비어 있으면 아직 테스트를 만들기 전인 기능이다(ID 검사가 건너뛴다).
- 이 파일은 메인 대화가 적는다. 담당 서브에이전트는 보고에 행을 담는다(병렬 처리 규칙 4).
- 선별 실행: `.venv/bin/python manage.py test <라벨>` — 라벨은 `<앱>.tests.<파일>` 또는 그 안의 `클래스.테스트 이름`.

| 기능 ID | 기능 | 코드 (파일:함수) | 테스트 (ID → 이름) | 검증 기준 |
|---|---|---|---|---|
| F-CATALOG-001 | 판매 중인 상품만 목록에 보인다 | `catalog/views.py:product_list` | T-CATALOG-001-FUNC-001 → test_r1_only_active_products | 1 · R1 |
| F-CATALOG-002 | 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다 | `catalog/views.py:product_list` | T-CATALOG-002-FUNC-001 → test_r2_category_order_then_name | 1 · R2 |
| F-CATALOG-003 | 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다 | `catalog/views.py:product_list` · `catalog/models.py:Product.ingredient_names` · `templates/catalog/product_list.html` | T-CATALOG-003-FUNC-001 → test_r3_ingredients_three_or_more | 1 · R3 |
| F-CATALOG-004 | 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다 | `catalog/views.py:product_list` · `catalog/models.py:Product.stock_total` · `templates/catalog/product_list.html` | T-CATALOG-004-FUNC-001 → test_r4_stock_open_stores_only · T-CATALOG-004-FUNC-002 → test_r4_stock_zero_and_one | 1 · R4 |
| F-CATALOG-005 | 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다(목록 · 상세) | `catalog/views.py:product_list` · `catalog/models.py:Product.rating_summary` · `catalog/shop_views.py:product_detail` · `templates/catalog/product_list.html` · `templates/catalog/product_detail.html` | T-CATALOG-005-FUNC-001 → test_r5_rating_in_list · T-CATALOG-005-FUNC-002 → test_r5_rating_in_detail | 1 · R5 |
| F-CATALOG-006 | 상품명을 누르면 그 상품의 상세 화면으로 간다 | `templates/catalog/product_list.html` · `catalog/shop_views.py:product_detail` · `catalog/urls.py` | T-CATALOG-006-FUNC-001 → test_r6_name_links_to_detail | 1 · R6 |
| F-CATALOG-007 | 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다 | `catalog/views.py:product_list` · `catalog/models.py:Product.stock_total` · `catalog/models.py:Product.rating_summary` | T-CATALOG-007-FUNC-001 → test_r7_changes_visible_on_next_request | 1 · R7 |
| F-CATALOG-008 | 목록을 여는 쿼리 수가 상품 수와 무관하다 | `catalog/views.py:product_list` · `catalog/models.py:Product` | T-CATALOG-008-REG-001 → test_g1_query_count_independent_of_products | 1 · G1 |
| F-COMMON-001 | 홈 · 상품 목록 · 종류 선택 · 상품 상세 화면이 열린다 | 공용: `templates/base.html` · 공용: `catalog/context_processors.py:member` · 공용: `catalog/pricing.py:discount_rate` · `bakery/urls.py` · `catalog/urls.py` · `catalog/views.py:home` | T-COMMON-001-FUNC-001 → test_pages_open | 공통 |
| F-PRICING-001 | 일반 등급에는 모든 화면에서 정가가 보인다 | `catalog/templatetags/member.py:member_price` · `templates/catalog/product_list.html` · `catalog/shop_views.py:product_detail` · `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` · `catalog/shop_views.py:order_complete` · 공용: `catalog/context_processors.py:member` · `catalog/pricing.py:member_price` · `catalog/pricing.py:discount_rate` | T-PRICING-001-FUNC-001 → test_p1_basic_sees_list_price | 2 · P1 |
| F-PRICING-002 | 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 | `catalog/templatetags/member.py:member_price` · `templates/catalog/product_list.html` · `catalog/shop_views.py:product_detail` · `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` · `templates/catalog/product_detail.html` · `templates/catalog/cart.html` · `templates/catalog/order_complete.html` · `catalog/pricing.py:member_price` · `catalog/pricing.py:discount_rate` | T-PRICING-002-FUNC-001 → test_p2_gold_price_floors_to_10won | 2 · P2 |
| F-PRICING-003 | 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 | `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` · `catalog/shop_views.py:order_complete` · `templates/catalog/cart.html` · `templates/catalog/order_complete.html` · `catalog/pricing.py:member_price` · `catalog/pricing.py:discount_rate` | T-PRICING-003-FUNC-001 → test_p3_line_and_order_totals | 2 · P3 |
| F-PRICING-004 | 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 | 공용: `templates/partials/header_extra.html` · 공용: `catalog/context_processors.py:member` · `catalog/pricing.py:member_price` · `catalog/pricing.py:discount_rate` | T-PRICING-004-FUNC-001 → test_p4_banner_shows_applied_rate | 2 · P4 |
| F-PRICING-005 | 장바구니 단가도 상세 화면의 회원가와 같다 | `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:product_detail` · `catalog/shop_views.py:order_create` · `catalog/pricing.py:member_price` · `catalog/pricing.py:discount_rate` | T-PRICING-005-REG-001 → test_c1_cart_unit_matches_detail | 2 · C1 |
| F-PRICING-006 | 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 | `catalog/templatetags/member.py:member_price` · `catalog/shop_views.py:product_detail` · `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` · 공용: `templates/partials/header_extra.html` · 공용: `catalog/context_processors.py:member` · `catalog/pricing.py:member_price` · `catalog/pricing.py:discount_rate` | T-PRICING-006-REG-001 → test_g1_screens_follow_rate_setting | 2 · G1 |
| F-PRICING-007 | 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 | `bakery/settings.py:MEMBER_DISCOUNT_RATES` · `catalog/shop_views.py` · `catalog/templatetags/member.py:member_price` · 공용: `templates/partials/header_extra.html` · `catalog/pricing.py:member_price` · `catalog/pricing.py:discount_rate` | T-PRICING-007-REG-001 → test_g2_rate_read_in_one_place | 2 · G2 |
| F-PICKUP-001 | 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 | `reservations/views.py:reservation_new` · `templates/reservations/done.html` | T-PICKUP-001-FUNC-001 → test_ok_valid_reservation_saved | 3 · OK |
| F-PICKUP-002 | 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 | `reservations/views.py:reservation_new` | T-PICKUP-002-FUNC-001 → test_rp2_pickup_time_within_opening_hours | 3 · RP2 |
| F-PICKUP-003 | 픽업은 지금부터 2시간 뒤부터 받는다 | `reservations/views.py:reservation_new` | T-PICKUP-003-FUNC-001 → test_rp3_two_hours_from_now | 3 · RP3 |
| F-PICKUP-004 | 픽업 날짜는 오늘부터 7일 이내만 받는다 | `reservations/views.py:reservation_new` | T-PICKUP-004-FUNC-001 → test_rp4_within_seven_days | 3 · RP4 |
| F-PICKUP-005 | 한 번에 1~10개만 받는다 | `reservations/views.py:reservation_new` | T-PICKUP-005-FUNC-001 → test_rp5_quantity_one_to_ten | 3 · RP5 |
| F-PICKUP-006 | 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 | `reservations/views.py:reservation_new` · `reservations/models.py:DailyCapacity` | T-PICKUP-006-FUNC-001 → test_rp6_same_time_over_daily_limit | 3 · RP6 |
| F-PICKUP-007 | 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 | `reservations/views.py:reservation_new` · `templates/reservations/new.html` | T-PICKUP-007-FUNC-001 → test_prio_highest_priority_message_only | 3 · PRIO |
| F-PICKUP-008 | 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 | `reservations/views.py:reservation_new` · `reservations/models.py:PickupSetting` | T-PICKUP-008-REG-001 → test_c1_closed_weekday_rejected_open_weekday_accepted | 3 · C1 |
| F-PICKUP-009 | 하루 한도는 시각이 달라도 그날 합계로 센다 | `reservations/views.py:reservation_new` · `reservations/models.py:DailyCapacity` | T-PICKUP-009-REG-001 → test_c2_daily_limit_counts_whole_day | 3 · C2 |
| F-COMMON-002 | 픽업 예약 화면이 열린다 | 공용: `templates/base.html` · 공용: `templates/partials/header_extra.html` · `templates/partials/nav_extra.html` · `reservations/urls.py` · `reservations/views.py:reservation_new` · `templates/reservations/new.html` | T-COMMON-002-FUNC-001 → test_ok_reservation_page_opens | 3 · OK |
