"""문제 3 회귀 테스트 — 픽업 예약의 지킬 기능(고치기 전후 모두 통과).

정답은 업무 규칙(docs/rules-3.md RP2~RP6 · 제약 1~3)으로 정한 결과다. 데이터는 notes/keep-3.md 「정답 데이터셋」 그대로다.
공통 조건: 본점 08:00~20:00 · 월요일 휴무, 상품 호두 깜빠뉴, 지금 = 2026-12-01(화) 14:00 서울 시각.
픽업 날짜는 화~토요일로 잡는다(월 · 일은 재현 테스트 C1의 휴무 요일 판단이 걸려 있다).
"""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity
from reservations.tests.flow import frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"  # 화요일
PRODUCT = "walnut-campagne"
DONE = "예약 완료"
MSG_TIME = "픽업 시각은 08:00~19:30 사이여야 합니다."
MSG_LEAD = "픽업은 지금부터 2시간 뒤부터 예약할 수 있습니다."
MSG_DAYS = "픽업은 오늘부터 7일 이내로만 예약할 수 있습니다."
MSG_QUANTITY = "한 번에 1~10개까지 예약할 수 있습니다."
MSG_OVER_2 = "선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 2개)."


class PickupFeatureTest(TestCase):
    def setUp(self):
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)  # 08:00~20:00, 월요일 휴무
        self.product = make_product("호두 깜빠뉴", make_category("빵", "bread"), slug=PRODUCT)

    # 기능: 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 (OK) · F-PICKUP-001 · T-PICKUP-001-FUNC-001
    def test_ok_valid_reservation_saved(self):
        # Given: 예약이 하나도 없다. 수요일 12-02 11:00, 2개(E1)
        self.assertEqual(saved_counts(), {"reservations": 0, "notifications": 0})
        # When
        with frozen_now(NOW):
            result = reserve(self.client, self.store, PRODUCT, 2, "2026-12-02", "11:00")
        # Then: 「예약 완료: 확인 번호 P00001」 꼴로 보이고, 예약 1건 · 알림 1건이 저장된다(제약 2)
        self.assertTrue(result["ok"], f"규칙을 모두 지켰는데 「{result['message']}」")
        self.assertRegex(result["message"], r"^예약 완료: 확인 번호 P\d{5}$")
        self.assertEqual(saved_counts(), {"reservations": 1, "notifications": 1})

    # 기능: 픽업 예약 화면이 열린다 (OK) · F-COMMON-002 · T-COMMON-002-FUNC-001
    def test_ok_reservation_page_opens(self):
        # Given: 본점과 호두 깜빠뉴가 있다(setUp)
        # When
        with frozen_now(NOW):
            response = self.client.get("/reservations/new/")
        # Then: 화면이 열리고 제목 · 예약하기 버튼 · 매장 · 상품 · 예약 현황 표가 보인다
        self.assertEqual(response.status_code, 200)
        for text in ["픽업 예약", "예약하기", "본점", "호두 깜빠뉴", "예약 현황", "아직 예약이 없습니다."]:
            with self.subTest(text=text):
                self.assertContains(response, text)

    # 기능: 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 (RP2) · F-PICKUP-002 · T-PICKUP-002-FUNC-001
    def test_rp2_pickup_time_within_opening_hours(self):
        # Given: 마지막 픽업 = 20:00 − 30분 = 19:30, 여는 시각 08:00(둘 다 포함). 수요일 12-02, 2개
        rows = [("19:30", DONE), ("19:31", MSG_TIME), ("08:00", DONE), ("07:59", MSG_TIME)]  # 정답 데이터셋 한 줄 = 한 행
        for pickup_time, expected in rows:
            with self.subTest(pickup_time=pickup_time):
                before = saved_counts()
                # When
                with frozen_now(NOW):
                    result = reserve(self.client, self.store, PRODUCT, 2, "2026-12-02", pickup_time)
                # Then
                if expected == DONE:
                    self.assertTrue(result["ok"], f"{pickup_time}은 받아야 하는데 「{result['message']}」")
                    self.assertEqual(saved_counts(), {"reservations": before["reservations"] + 1,
                                                      "notifications": before["notifications"] + 1})
                else:
                    self.assertEqual(result["message"], expected)
                    self.assertEqual(saved_counts(), before, "거절이면 예약 · 알림을 저장하지 않는다(저장 0건)")

    # 기능: 픽업은 지금부터 2시간 뒤부터 받는다 (RP3) · F-PICKUP-003 · T-PICKUP-003-FUNC-001
    def test_rp3_two_hours_from_now(self):
        # Given: 지금 12-01(화) 14:00 + 2시간 = 16:00(포함). 오늘 픽업, 2개
        rows = [("16:00", DONE), ("15:59", MSG_LEAD)]  # 정답 데이터셋 한 줄 = 한 행
        for pickup_time, expected in rows:
            with self.subTest(pickup_time=pickup_time):
                before = saved_counts()
                # When
                with frozen_now(NOW):
                    result = reserve(self.client, self.store, PRODUCT, 2, "2026-12-01", pickup_time)
                # Then
                if expected == DONE:
                    self.assertTrue(result["ok"], f"{pickup_time}은 받아야 하는데 「{result['message']}」")
                    self.assertEqual(saved_counts(), {"reservations": before["reservations"] + 1,
                                                      "notifications": before["notifications"] + 1})
                else:
                    self.assertEqual(result["message"], expected)
                    self.assertEqual(saved_counts(), before, "거절이면 예약 · 알림을 저장하지 않는다(저장 0건)")

    # 기능: 픽업 날짜는 오늘부터 7일 이내만 받는다 (RP4) · F-PICKUP-004 · T-PICKUP-004-FUNC-001
    def test_rp4_within_seven_days(self):
        # Given: 오늘 12-01 + 7일 = 12-08(화, 7일째 포함), 12-09(수)는 8일째. 11:00, 2개
        rows = [("2026-12-08", DONE), ("2026-12-09", MSG_DAYS)]  # 정답 데이터셋 한 줄 = 한 행
        for pickup_date, expected in rows:
            with self.subTest(pickup_date=pickup_date):
                before = saved_counts()
                # When
                with frozen_now(NOW):
                    result = reserve(self.client, self.store, PRODUCT, 2, pickup_date, "11:00")
                # Then
                if expected == DONE:
                    self.assertTrue(result["ok"], f"{pickup_date}는 받아야 하는데 「{result['message']}」")
                    self.assertEqual(saved_counts(), {"reservations": before["reservations"] + 1,
                                                      "notifications": before["notifications"] + 1})
                else:
                    self.assertEqual(result["message"], expected)
                    self.assertEqual(saved_counts(), before, "거절이면 예약 · 알림을 저장하지 않는다(저장 0건)")

    # 기능: 한 번에 1~10개만 받는다 (RP5) · F-PICKUP-005 · T-PICKUP-005-FUNC-001
    def test_rp5_quantity_one_to_ten(self):
        # Given: 수요일 12-02 11:00, 기본 한도 20개(받는 1 + 10 = 11개라 한도에 걸리지 않는다)
        rows = [(1, DONE), (10, DONE), (0, MSG_QUANTITY), (11, MSG_QUANTITY)]  # 정답 데이터셋 한 줄 = 한 행
        for quantity, expected in rows:
            with self.subTest(quantity=quantity):
                before = saved_counts()
                # When
                with frozen_now(NOW):
                    result = reserve(self.client, self.store, PRODUCT, quantity, "2026-12-02", "11:00")
                # Then
                if expected == DONE:
                    self.assertTrue(result["ok"], f"{quantity}개는 받아야 하는데 「{result['message']}」")
                    self.assertEqual(saved_counts(), {"reservations": before["reservations"] + 1,
                                                      "notifications": before["notifications"] + 1})
                else:
                    self.assertEqual(result["message"], expected)
                    self.assertEqual(saved_counts(), before, "거절이면 예약 · 알림을 저장하지 않는다(저장 0건)")

    # 기능: 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 (RP6) · F-PICKUP-006 · T-PICKUP-006-FUNC-001
    def test_rp6_same_time_over_daily_limit(self):
        # Given: 본점 · 호두 깜빠뉴 한도 12개. 행마다 다른 날(수 · 목)에 같은 시각 11:00 예약 10개를 먼저 받아 둔다
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        rows = [("2026-12-02", 2, DONE), ("2026-12-03", 3, MSG_OVER_2)]  # 정답 데이터셋 한 줄 = 한 행
        for pickup_date, quantity, expected in rows:
            with self.subTest(pickup_date=pickup_date, quantity=quantity):
                with frozen_now(NOW):
                    first = reserve(self.client, self.store, PRODUCT, 10, pickup_date, "11:00")
                self.assertTrue(first["ok"], f"먼저 받아 둘 10개가 거절됨: 「{first['message']}」")
                before = saved_counts()
                # When: 같은 날 같은 시각 11:00에 이번 수량
                with frozen_now(NOW):
                    result = reserve(self.client, self.store, PRODUCT, quantity, pickup_date, "11:00")
                # Then: 10 + 2 = 12는 받고, 10 + 3 > 12는 남은 수량 12 − 10 = 2개를 안내하고 저장하지 않는다
                if expected == DONE:
                    self.assertTrue(result["ok"], f"10 + {quantity} ≤ 12인데 「{result['message']}」")
                    self.assertEqual(saved_counts(), {"reservations": before["reservations"] + 1,
                                                      "notifications": before["notifications"] + 1})
                else:
                    self.assertEqual(result["message"], expected)
                    self.assertEqual(saved_counts(), before, "거절이면 예약 · 알림을 저장하지 않는다(저장 0건)")

    # 기능: 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 (PRIO) · F-PICKUP-007 · T-PICKUP-007-FUNC-001
    def test_prio_highest_priority_message_only(self):
        # Given: 수량 11개(RP5) + 12-09 8일째(RP4) + 07:59(RP2)를 함께 어긴다
        rows = [(11, "2026-12-09", "07:59", MSG_QUANTITY)]  # 정답 데이터셋 한 줄 = 한 행
        for quantity, pickup_date, pickup_time, expected in rows:
            with self.subTest(quantity=quantity, pickup_date=pickup_date, pickup_time=pickup_time):
                # When
                with frozen_now(NOW):
                    result = reserve(self.client, self.store, PRODUCT, quantity, pickup_date, pickup_time)
                # Then: 제약 1의 첫 순위(수량) 안내 하나만 보이고 다른 안내는 섞이지 않는다. 저장 0건
                self.assertEqual(result["message"], expected)
                for other in [MSG_DAYS, MSG_TIME]:
                    self.assertNotIn(other, result["message"])
                self.assertEqual(saved_counts(), {"reservations": 0, "notifications": 0})
