# 원인 분석 — 올리는 중의 실패

## K7 검색: 「bread」 검색에서 Bagel이 빠진다

- 실패: `test_k7_search` — 원본 `Bread: Bagel · Bread: Black bread · Blog post …` / 새 판 `Bread: Black bread · Blog post …` (Bagel 한 줄이 없다)
- Bagel 페이지(pk 39)의 제목 · 소개 · 본문 어디에도 「bread」가 없다(본문 `[]`, 색인 필드는 title · body — `bakerydemo/breads/models.py:139-141`).
- 원본 DB의 검색 색인(`wagtailsearch_indexentry`)에서 object_id 39는 두 줄이다: `wagtailimages.image 39 「Rye Bread」` · `breads.breadpage 39 「Bagel」`.
- 원본 Wagtail 2.16의 SQLite 검색 백엔드는 맞은 색인 줄의 object_id만으로 결과를 고른다(`.venv/lib/python3.10/site-packages/wagtail/search/backends/database/sqlite/sqlite.py:471` — `obj_ids = [obj.index_entry.object_id …]`). 그래서 **이미지 「Rye Bread」(id 39)가 맞자 같은 번호의 빵 페이지 Bagel이 결과에 끼었다** — 원본의 버그다.
- Wagtail 8.1(django-modelsearch)은 모델(content type)을 가려 고르므로 Bagel이 나오지 않는다. 앱 코드의 문제가 아니다.

| 방법 | 내용 | 결과 |
|---|---|---|
| A. 기대값을 고친다(사람이 한다) | `tests/expected/pages.json`의 `/search/?q=bread`에서 「Bread」「Bagel」 두 줄을 뺀다 | 버그가 고쳐진 새 동작을 지킨다 |
| B. 원본 버그를 재현한다 | 검색 뷰에서 다른 모델의 같은 번호까지 섞는 코드를 일부러 넣는다 | 테스트는 그대로 통과하지만 틀린 결과를 일부러 만든다(추천하지 않음) |
