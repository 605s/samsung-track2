"""문제 2 회귀 테스트 — 회원가의 지킬 기능(고치기 전후 모두 통과).

기대값은 업무 규칙(docs/rules-2.md)으로 계산한 값이다. 데이터는 notes/keep-2.md 「정답 데이터셋」 그대로다.
골드 등급의 정가 4,350원 상품의 장바구니 단가는 지금 틀린 알려진 버그라 재현 테스트 C1(test_2_problem.py)이 본다.
"""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import _rows, _text, screen_prices, set_tier


class PricingFeatureTest(TestCase):
    def setUp(self):
        bread = make_category("식빵·하드빵", "bread", display_order=1)
        make_product("호두 깜빠뉴", bread, price=4350, slug="walnut")
        make_product("버터 브레드", bread, price=5000, slug="butter")
        make_product("우유 식빵", bread, price=2995, slug="milk")

    # 기능: 일반 등급에는 모든 화면에서 정가가 보인다 (P1) · F-PRICING-001 · T-PRICING-001-FUNC-001
    def test_p1_basic_sees_list_price(self):
        # Given: 정답 데이터셋 한 줄 = 한 행 (상품, 등급, 수량, 화면마다 나와야 하는 글자)
        rows = [
            # 정가 4,350원 상품을 일반 등급으로 → 4,350원 (할인율 0% → 정가 그대로), 배너 없음
            ("walnut", "basic", 1, {"list": "4,350원", "detail": "4,350원", "cart_unit": "4,350원",
                                    "order_unit": "4,350원", "banner": ""}),
            # 같은 상품을 골드 등급으로 → 4,350 × 90 ÷ 100 = 3,915 → 3,910원 (장바구니는 C1이 본다)
            ("walnut", "gold", 1, {"list": "3,910원", "detail": "3,910원", "order_unit": "3,910원"}),
            # 일반 등급, 정가 2,995원 상품 3개 → 단가 2,995원 · 줄 금액 2,995 × 3 = 8,985원 · 배너 없음
            ("milk", "basic", 3, {"list": "2,995원", "detail": "2,995원", "cart_unit": "2,995원",
                                  "cart_line": "8,985원", "cart_total": "8,985원", "order_unit": "2,995원",
                                  "order_total": "8,985원", "banner": ""}),
        ]
        for slug, tier, quantity, expected in rows:
            with self.subTest(slug=slug, tier=tier, quantity=quantity):
                # When: 제공 도구로 등급 선택 → 목록 → 상세 → 장바구니 → 주문을 따라 한다
                seen = screen_prices(self.client, slug, quantity=quantity, tier=tier)
                # Then: 화면에 보이는 금액 · 배너 글자
                self.assertEqual({key: seen[key] for key in expected}, expected)

    # 기능: 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 (P2) · F-PRICING-002 · T-PRICING-002-FUNC-001
    def test_p2_gold_price_floors_to_10won(self):
        # Given: 정답 데이터셋 한 줄 = 한 행 — 버릴 끝자리가 있는 정가와 없는 정가
        rows = [
            # 정가 4,350원 → 4,350 × 90 ÷ 100 = 3,915 → 3,910원 (이 상품의 장바구니 단가는 C1이 본다)
            ("walnut", {"list": "3,910원", "detail": "3,910원", "order_unit": "3,910원"}),
            # 정가 5,000원 → 5,000 × 90 ÷ 100 = 4,500 → 4,500원 (목록 · 상세 · 장바구니 · 주문 모두)
            ("butter", {"list": "4,500원", "detail": "4,500원", "cart_unit": "4,500원", "order_unit": "4,500원"}),
        ]
        for slug, expected in rows:
            with self.subTest(slug=slug):
                # When: 골드 등급으로 다섯 화면을 따라 한다
                seen = screen_prices(self.client, slug, quantity=1, tier="gold")
                # Then: 화면마다 보이는 골드 회원가
                self.assertEqual({key: seen[key] for key in expected}, expected)

    # 기능: 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 (P3) · F-PRICING-003 · T-PRICING-003-FUNC-001
    def test_p3_line_and_order_totals(self):
        # Given: 정답 데이터셋 한 줄 = 한 행 (골드 주문에 담을 상품과 수량, 주문 완료 화면의 줄 금액 · 주문 금액)
        rows = [
            # 회원가 3,910원 상품 2개 → 줄 금액 3,910 × 2 = 7,820원
            ([("walnut", 2)], {"walnut": "7,820원"}, "7,820원"),
            # 3,910원 2개 + 4,500원 1개 → 7,820 + 4,500 = 주문 금액 12,320원
            ([("walnut", 2), ("butter", 1)], {"walnut": "7,820원", "butter": "4,500원"}, "12,320원"),
        ]
        for items, expected_lines, expected_total in rows:
            with self.subTest(items=items):
                set_tier(self.client, "gold")
                self.client.post("/cart/clear/")
                for slug, quantity in items:
                    self.client.post(f"/cart/add/{slug}/", {"quantity": quantity})
                # When: 주문하고 주문 완료 화면을 연다
                page = self.client.post("/order/", follow=True).content.decode("utf-8")
                # Then: 주문 완료 화면의 줄 금액과 주문 금액
                lines = {row["slug"]: row["line_total"] for row in _rows(page, "data-line")}
                self.assertEqual(lines, expected_lines)
                self.assertEqual(_text(page, "order-total"), expected_total)

    # 기능: 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 (P4) · F-PRICING-004 · T-PRICING-004-FUNC-001
    def test_p4_banner_shows_applied_rate(self):
        # Given: 정답 데이터셋 한 줄 = 한 행 — 할인율 10%(지금 설정)인 골드 등급
        rows = [
            # → 「골드 회원 10% 할인」, 같은 화면 회원가는 10%를 적용한 4,350 × 90 ÷ 100 = 3,915 → 3,910원
            ("walnut", {"banner": "골드 회원 10% 할인", "detail": "3,910원"}),
        ]
        for slug, expected in rows:
            with self.subTest(slug=slug):
                # When: 골드 등급으로 화면을 따라 한다
                seen = screen_prices(self.client, slug, quantity=1, tier="gold")
                # Then: 상세 화면의 헤더 배너 문구와 그 화면에 적용된 회원가
                self.assertEqual({key: seen[key] for key in expected}, expected)
