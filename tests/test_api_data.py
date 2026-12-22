"""외부 연동 API와 데이터 — notes/keep.md K9 · K10. 기대값은 원본의 실제 응답(tests/expected/)."""

from wagtail.images import get_image_model

from tests import support
from tests.urls_under_test import API_URLS

API = support.expected("api")
DATA = support.expected("data")


class ApiDataTest(support.SiteTestCase):
    # 기능: 외부 연동 API — /api/v2/pages/ · /api/v2/images/ 응답의 항목 이름과 값이 그대로다 (K9)
    def test_k9_api_responses(self):
        for url in API_URLS:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), API[url])

    # 기능: 데이터 — 예제 데이터의 페이지 31개(live 31) · 이미지 37개가 그대로다 (K10)
    def test_k10_pages_and_images(self):
        try:
            from wagtail.models import Page
        except ImportError:
            from wagtail.core.models import Page
        self.assertEqual(
            {"pages": Page.objects.count(), "live_pages": Page.objects.live().count(),
             "images": get_image_model().objects.count()},
            DATA,
        )
