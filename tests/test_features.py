"""기능 중심(특성) 테스트 — notes/keep.md 의 한 줄(K 번호)이 테스트 하나다.

기대값은 2022년 원본이 실제로 낸 출력(tests/expected/)이다. 「옳은 동작」이 아니라 「지금 동작」을 지킨다.
확인은 유저가 보는 글 · 순서 · 링크로 한다(HTML 세부와 화면 뒤 부품은 보지 않는다).
"""

from django.contrib.staticfiles import finders

from tests import support
from tests.urls_under_test import CONTACT_POST

PAGES = support.expected("pages")
MENU = support.expected("menu")
CONTACT = support.expected("contact")
TOP_MENU = [["The Wagtail Bakery", "/"], ["Breads", "/breads/"], ["Locations", "/locations/"], ["Blog", "/blog/"],
            ["Gallery", "/gallery/"], ["Contact Us", "/contact-us/"], ["About", "/about/"]]


class SiteFeatureTest(support.SiteTestCase):
    def assertPage(self, url):
        with support.frozen_now():
            seen = self.view(url)
        want = PAGES[url]
        self.assertEqual(seen["texts"], want["texts"], f"{url} 화면의 글")
        self.assertEqual(seen["links"], want["links"], f"{url} 화면의 링크")

    # 기능: 메뉴 — 어느 화면에서든 위 메뉴로 이동한다 (K1)
    def test_k1_top_menu_on_every_page(self):
        for url in support_urls():
            with self.subTest(url=url):
                self.assertEqual(PAGES[url]["links"][:7], TOP_MENU)  # 원본 기대값 자체의 확인
                with support.frozen_now():
                    seen = self.view(url) if PAGES[url]["status"] == 200 else None
                if seen:
                    self.assertEqual(seen["links"][:7], TOP_MENU)

    # 기능: 좁은 화면 메뉴 — ☰ 단추가 보이고, 누르면 같은 메뉴가 펼쳐진다 (K2)
    def test_k2_mobile_menu_toggle(self):
        page = support.read_page(self.client.get("/").content.decode())
        toggles = [b for b in page.buttons if b.get("aria-label") == MENU["toggle_label"]]
        self.assertEqual(len(toggles), 1, "☰ 단추(aria-label 「Mobile menu」)가 하나 있다")
        toggle = toggles[0]
        target = (toggle.get("data-target") or toggle.get("data-bs-target") or "#" + toggle.get("aria-controls", "")).lstrip("#")
        self.assertEqual(target, MENU["nav_id"], "단추가 펼칠 메뉴")
        self.assertIn(MENU["nav_id"], page.ids, "펼쳐질 메뉴가 화면에 있다")
        for src in page.scripts:  # 단추를 움직이는 스크립트 파일이 실제로 있다
            if src.startswith("/static/"):
                with self.subTest(script=src):
                    self.assertIsNotNone(finders.find(src[len("/static/"):]), src)
        self.assertTrue(page.scripts, "단추를 움직이는 스크립트가 화면에 실린다")

    # 기능: 블로그 목록 — 글이 날짜 최신순으로, 날짜와 지은이와 함께 보인다 (K3)
    def test_k3_blog_list_order(self):
        self.assertPage("/blog/")

    # 기능: 블로그 태그 — 태그를 누르면 그 태그의 글만 남는다 (K4)
    def test_k4_blog_tag_filter(self):
        tag_links = [l for l in PAGES["/blog/"]["links"] if l[1].startswith("/blog/tags/")]
        self.assertEqual([t for t, _ in tag_links],
                         ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"])
        seen = self.view("/blog/")
        self.assertEqual([l for l in seen["links"] if l[1].startswith("/blog/tags/")], tag_links)
        self.assertPage("/blog/tags/yeast/")

    # 기능: 빵 — 빵마다 원산지와 종류가 보인다(목록 · 상세) (K5)
    def test_k5_breads_origin_and_type(self):
        self.assertPage("/breads/")
        self.assertPage("/breads/anadama-bread/")

    # 기능: 매장 — 영업시간과 영업 상태 문구가 보인다(시각 고정 2019-03-04 월 10:00) (K6)
    def test_k6_locations_hours_and_status(self):
        self.assertPage("/locations/")
        self.assertPage("/locations/new-york/")

    # 기능: 검색 — 맞는 글 · 빵 · 매장이 나온다 (K7)
    def test_k7_search(self):
        self.assertPage("/search/?q=bread")
        self.assertPage("/search/?q=reykjavik")

    # 기능: 문의 — 보내면 감사 화면이 뜨고 문의 1건이 저장된다 (K8)
    def test_k8_contact_form(self):
        from wagtail.contrib.forms.models import FormSubmission

        self.assertPage("/contact-us/")
        before = FormSubmission.objects.count()
        response = self.client.post("/contact-us/", CONTACT_POST)
        self.assertEqual(response.status_code, CONTACT["status"])
        seen = support.page_view(response.content.decode())
        self.assertEqual(seen["texts"], CONTACT["texts"])
        self.assertEqual(FormSubmission.objects.count() - before, CONTACT["saved"])

    # 기능: 홈 — 제목 · 소개 · 「Learn more about Wagtail」 · 빵 소개 블록 (K11)
    def test_k11_home(self):
        self.assertPage("/")

    # 기능: 갤러리 — 이미지 제목이 원본 순서대로 보인다 (K12)
    def test_k12_gallery(self):
        self.assertPage("/gallery/")

    # 기능: 일반 페이지 — 본문과 위치 표시(Home › About)가 보인다 (K13)
    def test_k13_standard_page(self):
        self.assertPage("/about/")

    # 기능: 빵 목록 페이지 나누기 — previous · 1 (current) · next 단추 (K14)
    def test_k14_breads_pagination(self):
        texts = PAGES["/breads/"]["texts"]
        self.assertIn("previous", texts)
        self.assertIn("next", texts)
        seen = self.view("/breads/")["texts"]
        self.assertEqual(seen[texts.index("previous"):texts.index("next") + 1],
                         texts[texts.index("previous"):texts.index("next") + 1])

    # 기능: 없는 주소 — 404 화면이 뜬다 (K15)
    def test_k15_not_found(self):
        response = self.client.get("/no-such-page/")
        want = PAGES["/no-such-page/"]
        self.assertEqual(response.status_code, want["status"])
        seen = support.page_view(response.content.decode())
        self.assertEqual(seen["texts"], want["texts"])
        self.assertEqual(seen["links"], want["links"])


def support_urls():
    return [url for url in PAGES if url != "/no-such-page/"]
