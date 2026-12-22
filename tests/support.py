"""기능 중심 테스트의 공통 도구 — 예제 데이터 넣기, 화면에서 유저가 보는 글 · 링크 꺼내기, 기대값 읽기.

기대값(tests/expected/)은 2022년 원본(legacy-start · .venv)이 실제로 낸 출력이다. 여기서는 읽기만 한다.
"""

import json
import os
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED = Path(__file__).resolve().parent / "expected"

# 매장 영업 상태는 지금 시각에 따라 바뀐다 — 2019-03-04(월) 10:00(서버 시각, naive)으로 고정한다.
FIXED_NOW = datetime(2019, 3, 4, 10, 0, 0)


def expected(name):
    return json.loads((EXPECTED / f"{name}.json").read_text(encoding="utf-8"))


class _Page(HTMLParser):
    """유저가 보는 글(줄 단위, 순서 그대로)과 링크(글 · 주소)를 모은다. script · style · head 안은 보지 않는다."""

    SKIP = {"script", "style", "head", "noscript", "template"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.texts, self.links, self.buttons, self.scripts, self.ids = [], [], [], [], {}
        self._skip = 0
        self._link = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.SKIP:
            self._skip += 1
        if tag == "script" and a.get("src"):
            self.scripts.append(a["src"])
        if a.get("id"):
            self.ids[a["id"]] = tag
        if tag == "a" and a.get("href") is not None:
            self._link = [a["href"], []]
        if tag == "button":
            self.buttons.append(a)

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip:
            self._skip -= 1
        if tag == "a" and self._link is not None:
            self.links.append((" ".join(self._link[1]).strip(), self._link[0]))
            self._link = None

    def handle_data(self, data):
        if self._skip:
            return
        text = " ".join(data.split())
        if text:
            self.texts.append(text)
            if self._link is not None:
                self._link[1].append(text)


def read_page(html):
    page = _Page()
    page.feed(html)
    return page


def page_view(html):
    """기대값과 견줄 꼴: 보이는 글의 줄 목록과, 사이트 안 링크 (글, 주소) 목록."""
    page = read_page(html)
    internal = [[text, href] for text, href in page.links if href.startswith("/")]
    return {"texts": page.texts, "links": internal}


def load_example_data():
    """원본 서버와 같은 예제 데이터(bakerydemo/base/fixtures/bakerydemo.json)를 테스트 DB에 넣는다.

    load_initial_data 명령과 같은 순서다. 다만 미디어 파일 복사는 하지 않는다(저장소의 media 폴더를 바꾸지 않게).
    """
    try:
        from wagtail.models import Page, Site  # Wagtail 3.0 이후 경로
    except ImportError:
        from wagtail.core.models import Page, Site  # Wagtail 2.x(원본) 경로

    fixture = Path(settings.PROJECT_DIR) / "base" / "fixtures" / "bakerydemo.json"
    Site.objects.filter(hostname="localhost").delete()
    Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", str(fixture), verbosity=0)
    call_command("update_index", verbosity=0, stdout=open(os.devnull, "w"))


def frozen_now():
    """매장 영업 상태 계산의 지금 시각을 FIXED_NOW로 고정한다."""
    fake = mock.Mock(wraps=datetime)
    fake.now.return_value = FIXED_NOW
    return mock.patch("bakerydemo.locations.models.datetime", fake)


@override_settings(DEBUG=False)
class SiteTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_example_data()

    def view(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, url)
        return page_view(response.content.decode())
