"""문제 3 재현 테스트 — 받으면 안 되는 픽업 예약이 들어온다(고치기 전에는 실패가 정상, 고친 뒤 통과).

정답은 업무 규칙(docs/rules-3.md RP1 · RP6, 결정 테이블 E2 · E3 · E8 · E9)으로 정한 결과다.
지금 화면의 결과(월요일 예약 완료 · 한도를 넘긴 예약 완료)를 정답으로 옮겨 적지 않는다.
공통 조건: 본점 08:00~20:00 · 월요일 휴무, 상품 호두 깜빠뉴, 지금 = 2026-12-01(화) 14:00 서울 시각.
"""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity
from reservations.tests.flow import frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"  # 화요일
PRODUCT = "walnut-campagne"
DONE = "예약 완료"
MSG_CLOSED_MONDAY = "선택한 날(월요일)은 본점 휴무일입니다."
MSG_OVER_2 = "선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 2개)."


class PickupProblemTest(TestCase):
    def setUp(self):
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)  # 08:00~20:00, 월요일 휴무
        self.product = make_product("호두 깜빠뉴", make_category("빵", "bread"), slug=PRODUCT)

    # 기능: 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 (C1) · F-PICKUP-008 · T-PICKUP-008-REG-001
    def test_c1_closed_weekday_rejected_open_weekday_accepted(self):
        # Given: 본점은 월요일 휴무(0 = 월요일). 11:00, 2개
        rows = [("2026-12-07", "월", MSG_CLOSED_MONDAY), ("2026-12-06", "일", DONE)]  # E2 · E3 — 한 줄 = 한 행
        for pickup_date, weekday, expected in rows:
            with self.subTest(pickup_date=pickup_date, weekday=weekday):
                before = saved_counts()
                # When
                with frozen_now(NOW):
                    result = reserve(self.client, self.store, PRODUCT, 2, pickup_date, "11:00")
                # Then: 월요일은 휴무 안내로 거절하고 저장 0건, 일요일은 예약 완료
                if expected == DONE:
                    self.assertTrue(result["ok"], f"{weekday}요일은 휴무가 아닌데 「{result['message']}」")
                    self.assertEqual(saved_counts(), {"reservations": before["reservations"] + 1,
                                                      "notifications": before["notifications"] + 1})
                else:
                    self.assertEqual(result["message"], expected)
                    self.assertEqual(saved_counts(), before, "거절이면 예약 · 알림을 저장하지 않는다(저장 0건)")

    # 기능: 하루 한도는 시각이 달라도 그날 합계로 센다 (C2) · F-PICKUP-009 · T-PICKUP-009-REG-001
    def test_c2_daily_limit_counts_whole_day(self):
        # Given: 한도 12개. 행마다 다른 날(수 · 목) 11:00에 10개를 먼저 받아 둔다
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        rows = [("2026-12-02", 3, MSG_OVER_2), ("2026-12-03", 2, DONE)]  # E8 · E9 — 한 줄 = 한 행
        for pickup_date, quantity, expected in rows:
            with self.subTest(pickup_date=pickup_date, quantity=quantity):
                with frozen_now(NOW):
                    first = reserve(self.client, self.store, PRODUCT, 10, pickup_date, "11:00")
                self.assertTrue(first["ok"], f"먼저 받아 둘 10개가 거절됨: 「{first['message']}」")
                before = saved_counts()
                # When: 같은 날 다른 시각 12:00에 이번 수량
                with frozen_now(NOW):
                    result = reserve(self.client, self.store, PRODUCT, quantity, pickup_date, "12:00")
                # Then: 10 + 3 > 12는 남은 수량 2개를 안내하고 저장 0건, 10 + 2 = 12는 예약 완료
                if expected == DONE:
                    self.assertTrue(result["ok"], f"10 + {quantity} ≤ 12인데 「{result['message']}」")
                    self.assertEqual(saved_counts(), {"reservations": before["reservations"] + 1,
                                                      "notifications": before["notifications"] + 1})
                else:
                    self.assertEqual(result["message"], expected)
                    self.assertEqual(saved_counts(), before, "거절이면 예약 · 알림을 저장하지 않는다(저장 0건)")
