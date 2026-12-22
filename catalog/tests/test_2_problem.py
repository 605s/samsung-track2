"""문제 2 재현 테스트 — 고치기 전에는 실패가 정상, 고친 뒤 통과한다.

기대값은 업무 규칙(docs/rules-2.md)으로 계산한 값이다. 지금 화면의 장바구니 단가 3,920원은 버그라 정답으로 쓰지 않는다.
"""

from django.test import TestCase, override_settings

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import screen_prices
from harness.problems.p2_member_price import follow_report, source_report


class PricingProblemTest(TestCase):
    def setUp(self):
        bread = make_category("식빵·하드빵", "bread", display_order=1)
        make_product("호두 깜빠뉴", bread, price=4350, slug="walnut-campagne")

    # 기능: 장바구니 단가도 상세 화면의 회원가와 같다 (C1) · F-PRICING-005 · T-PRICING-005-REG-001
    def test_c1_cart_unit_matches_detail(self):
        # Given: 골드, 정가 4,350원 2개 → 단가 4,350 × 90 ÷ 100 = 3,915 → 3,910원, 줄 금액 · 합계 3,910 × 2 = 7,820원
        rows = [("walnut-campagne", 2, "3,910원", "7,820원")]
        for slug, quantity, unit, total in rows:
            with self.subTest(slug=slug, quantity=quantity):
                # When: 상세 → 장바구니 → 주문을 따라 한다
                seen = screen_prices(self.client, slug, quantity=quantity, tier="gold")
                # Then: 장바구니 단가 = 상세 회원가, 장바구니 합계 = 주문 금액 (모두 규칙값)
                self.assertEqual(
                    {"detail": seen["detail"], "cart_unit": seen["cart_unit"], "cart_line": seen["cart_line"],
                     "cart_total": seen["cart_total"], "order_total": seen["order_total"]},
                    {"detail": unit, "cart_unit": unit, "cart_line": total, "cart_total": total, "order_total": total},
                    f" : 장바구니 단가 {seen['cart_unit']} · 상세 회원가 {seen['detail']} / "
                    f"장바구니 합계 {seen['cart_total']} · 주문 금액 {seen['order_total']} — 모두 {unit} · {total}이어야 한다",
                )

    # 기능: 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 (G1) · F-PRICING-006 · T-PRICING-006-REG-001
    def test_g1_screens_follow_rate_setting(self):
        # Given: 테스트 안에서만 골드 할인율을 15%로 덮어쓴다 → 4,350 × 85 ÷ 100 = 3,697.5 → 3,690원, 「골드 회원 15% 할인」
        with override_settings(MEMBER_DISCOUNT_RATES={"basic": 0, "gold": 15}):
            # When: 골드, 정가 4,350원 2개로 다섯 화면을 따라 한다
            report = follow_report(screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold"))
        # Then: 다섯 화면(목록 · 상세 · 장바구니 · 주문 · 헤더 배너) 모두 규칙값을 보인다
        missed = [f"{name} {value}" for name, (ok, value) in report.items() if not ok]
        self.assertEqual(
            sum(ok for ok, _ in report.values()), 5,
            f" : 설정 반영 화면 {5 - len(missed)}/5 — 따라가지 않는 화면: {', '.join(missed)}",
        )

    # 기능: 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 (G2) · F-PRICING-007 · T-PRICING-007-REG-001
    def test_g2_rate_read_in_one_place(self):
        # Given: 지금 앱 코드(catalog/ 의 .py · templates/ 의 .html)
        # When: 설정 참조와 하드코딩 위치를 찾는다
        found = source_report()
        # Then: 설정 참조 1곳 · 하드코딩 0곳
        self.assertEqual(
            (len(found["setting_reads"]), len(found["literals"])), (1, 0),
            f" : 설정 참조 {len(found['setting_reads'])}곳 {found['setting_reads']} · "
            f"하드코딩 {len(found['literals'])}곳 {found['literals']} — 1곳 · 0곳이어야 한다",
        )
