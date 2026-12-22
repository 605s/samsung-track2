"""문제 1 회귀 테스트 — 상품 목록의 지킬 기능(고치기 전후 모두 통과).

기대값은 업무 규칙(docs/rules-1.md)으로 계산한 값이다. 데이터는 notes/keep-1.md 「정답 데이터셋」 그대로다.
"""

import re

from django.test import TestCase

from catalog.models import Review, Stock
from catalog.tests.factories import make_category, make_product, make_store
from catalog.tests.pages import by_name, names, read_rows


def list_rows(client, url="/products/"):
    return read_rows(client.get(url).content)


def detail_rating(client, slug):
    """상품 상세 화면의 리뷰 머리에 보이는 별점 글자."""
    html = client.get(f"/products/{slug}/").content.decode("utf-8")
    match = re.search(r"<h2>\s*리뷰\s*<span[^>]*>(.*?)</span>", html, flags=re.S)
    return " ".join(match.group(1).split()) if match else None


class ProductListFeatureTest(TestCase):
    def setUp(self):
        self.cake = make_category("케이크", "cake", display_order=1)
        self.bread = make_category("식빵", "bread", display_order=2)
        self.open1 = make_store("본점")
        self.open2 = make_store("강남점")
        self.closed = make_store("수원점", is_open=False)

    # 기능: 판매 중인 상품만 목록에 보인다
    def test_r1_only_active_products(self):
        for i in range(5):
            make_product(f"판매 상품 {i}", self.cake)
        make_product("판매 중지 상품", self.cake, is_active=False)
        rows = list_rows(self.client)
        self.assertEqual(len(rows), 5, f"판매 중 5개 + 판매 중지 1개 → 5줄이어야 하는데 {len(rows)}줄")
        self.assertNotIn("판매 중지 상품", names(rows), "판매 중지 상품이 목록에 보인다")

    # 기능: 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_category_order_then_name(self):
        make_product("우유 식빵", self.bread)
        make_product("호두 롤", self.cake)
        make_product("녹차 롤", self.cake)
        self.assertEqual(names(list_rows(self.client)), ["녹차 롤", "호두 롤", "우유 식빵"])

    # 기능: 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_ingredients_three_or_more(self):
        make_product("재료 셋", self.cake, ingredients=["버터", "밀가루", "달걀"])
        make_product("재료 넷", self.cake, ingredients=["버터", "밀가루", "달걀", "설탕"])
        make_product("재료 다섯", self.cake, ingredients=["호두", "버터", "밀가루", "설탕", "달걀"])
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows["재료 셋"]["ingredients"], "달걀, 밀가루, 버터", "재료 3개 → 3개 모두(외 0개 없이)")
        self.assertEqual(rows["재료 넷"]["ingredients"], "달걀, 밀가루, 버터 외 1개", "재료 4개 → 3개 + 외 1개")
        self.assertEqual(rows["재료 다섯"]["ingredients"], "달걀, 밀가루, 버터 외 2개", "넣은 순서와 달라도 가나다순")

    # 기능: 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_open_stores_only(self):
        make_product("섞인 재고", self.cake, stocks=[(self.open1, 3), (self.open2, 4), (self.closed, 10)],
                     reviews=[4, 5, 3, (1, True)])
        make_product("휴업 재고만", self.cake, stocks=[(self.closed, 5)])
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows["섞인 재고"]["stock"], "7개", "영업 3 + 4, 휴업 10 제외 → 7개(리뷰 수와 곱하지 않는다)")
        self.assertEqual(rows["휴업 재고만"]["stock"], "품절", "휴업 매장에만 재고 5개 → 품절")

    # 기능: 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_zero_and_one(self):
        make_product("재고 0", self.cake, stocks=[(self.open1, 0)])
        make_product("재고 1", self.cake, stocks=[(self.open1, 1)])
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows["재고 0"]["stock"], "품절", "영업 매장 재고 0개 → 품절")
        self.assertEqual(rows["재고 1"]["stock"], "1개", "영업 매장 재고 1개 → 1개")

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_rating_in_list(self):
        make_product("반올림 올림", self.cake, reviews=[4, 4, 5, 4, (1, True)],
                     stocks=[(self.open1, 3), (self.open2, 2)])
        make_product("반올림 내림", self.cake, reviews=[4, 4, 4, 5, 4, 4, 4, 4])
        make_product("리뷰 없음", self.cake)
        make_product("숨김만", self.cake, reviews=[(5, True)])
        make_product("리뷰 하나", self.cake, reviews=[5])
        rows = by_name(list_rows(self.client))
        self.assertEqual(rows["반올림 올림"]["rating"], "4.3 (4)", "4·4·5·4 + 숨김 1 → 평균 4.25 → 4.3 (4)")
        self.assertEqual(rows["반올림 내림"]["rating"], "4.1 (8)", "평균 4.125 → 4.1 (8)")
        self.assertEqual(rows["리뷰 없음"]["rating"], "리뷰 없음", "리뷰 0개 → 리뷰 없음")
        self.assertEqual(rows["숨김만"]["rating"], "리뷰 없음", "숨김 리뷰만 → 리뷰 없음")
        self.assertEqual(rows["리뷰 하나"]["rating"], "5.0 (1)", "리뷰 1개 5점 → 5.0 (1)")

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_rating_in_detail(self):
        rated = make_product("상세 별점", self.cake, reviews=[4, 4, 5, 4, (1, True)], slug="detail-rated")
        empty = make_product("상세 리뷰 없음", self.cake, slug="detail-empty")
        self.assertEqual(detail_rating(self.client, rated.slug), "4.3 (4)", "상세 별점도 목록과 같은 4.3 (4)")
        self.assertEqual(detail_rating(self.client, empty.slug), "리뷰 없음", "상세 리뷰 0개 → 리뷰 없음")

    # 기능: 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_name_links_to_detail(self):
        make_product("링크 상품", self.cake, slug="cake-001")
        row = by_name(list_rows(self.client))["링크 상품"]
        self.assertEqual(row["href"], "/products/cake-001/")
        self.assertEqual(self.client.get(row["href"]).status_code, 200)

    # 기능: 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_changes_visible_on_next_request(self):
        product = make_product("바뀌는 상품", self.cake, stocks=[(self.open1, 3), (self.open2, 4)], reviews=[4])
        first = by_name(list_rows(self.client))["바뀌는 상품"]
        self.assertEqual((first["stock"], first["rating"]), ("7개", "4.0 (1)"))
        Stock.objects.filter(product=product, store=self.open1).update(quantity=8)
        Review.objects.create(product=product, rating=2)
        second = by_name(list_rows(self.client))["바뀌는 상품"]
        self.assertEqual(second["stock"], "12개", "본점 3 → 8로 바꾼 뒤 → 8 + 4 = 12개")
        self.assertEqual(second["rating"], "3.0 (2)", "4점에 2점 리뷰를 더한 뒤 → 3.0 (2)")
