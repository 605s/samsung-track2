"""문제 2 ID 검사 — 기능 ID · 테스트 ID의 형식 · 중복 · 매핑(notes/FEATURE_MAP.md)과 테스트 주석의 어긋남을 잡는다."""

from django.test import SimpleTestCase

from catalog.tests import ids


class FeatureIdTest(SimpleTestCase):
    PROBLEM = 2

    # 기능: 문제 2 매핑의 기능 ID · 테스트 ID가 형식(F-{DOMAIN}-{NNN} · T-{DOMAIN}-{NNN}-{TYPE}-{NNN})을 지킨다
    def test_ids_format(self):
        problems = ids.format_problems(ids.rows_for(self.PROBLEM))
        self.assertEqual(problems, [], " : " + " / ".join(problems))

    # 기능: 기능 ID · 테스트 ID는 저장소 안에서 한 번씩만 쓰인다
    def test_ids_unique(self):
        problems = ids.duplicate_problems()
        self.assertEqual(problems, [], " : " + " / ".join(problems))

    # 기능: 문제 2 매핑의 테스트가 테스트 파일에 있고, 테스트 위 주석의 ID가 매핑과 같다
    def test_ids_match_tests(self):
        problems = ids.mismatch_problems(ids.rows_for(self.PROBLEM))
        self.assertEqual(problems, [], " : " + " / ".join(problems))
