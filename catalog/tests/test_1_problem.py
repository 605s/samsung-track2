"""문제 1 재현 테스트 — 고치기 전에는 실패가 정상, 고친 뒤 통과한다."""

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from catalog.tests.factories import make_category, make_products, make_store
from catalog.tests.pages import read_rows


class ProductListQueryTest(TestCase):
    def count_queries(self, url="/products/"):
        with CaptureQueriesContext(connection) as ctx:
            response = self.client.get(url)
        return len(ctx), len(read_rows(response.content))

    # 기능: 목록을 여는 쿼리 수가 상품 수와 무관하다
    def test_g1_query_count_independent_of_products(self):
        category = make_category("대량", "bulk", display_order=1)
        stores = [make_store(), make_store(), make_store(is_open=False)]
        make_products(5, category=category, stores=stores)
        small, rows_small = self.count_queries()
        make_products(20, category=category, stores=stores)
        large, rows_large = self.count_queries()
        self.assertEqual((rows_small, rows_large), (5, 25))
        self.assertTrue(
            large == small and large <= 8,
            f"상품 5개 → 쿼리 {small}개, 상품 25개 → 쿼리 {large}개({large - small}개 증가) — 증가 0개 · 8개 이하여야 한다",
        )
