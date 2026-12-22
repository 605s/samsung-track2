# 내가 내린 판단

| 날짜 | 판단 | 까닭 |
|---|---|---|
| 2026-12-22 | 권한에서 git commit · tag · push를 deny가 아니라 ask로 둔다 | 이번 실습은 사람이 Claude에게 커밋까지 맡겼다. 확인 창에서 한 번씩 승인한다 |
| 2026-12-22 | 매장 영업 상태는 2019-03-04(월) 10:00으로 시각을 고정해 테스트한다 | `LocationPage.is_open`이 `datetime.now()`(naive)를 써서 시각마다 결과가 바뀐다 |
| 2026-12-22 | 테스트 DB에는 load_initial_data와 같은 순서로 예제 데이터를 넣되 미디어 복사는 하지 않는다 | 저장소의 media 폴더를 테스트가 바꾸지 않게 |
| 2026-12-22 | ☰ 메뉴(K2)는 단추 · 펼칠 메뉴 id · 실리는 스크립트 파일이 있는지로 확인한다(브라우저 클릭은 서버에서 직접 본다) | Django 테스트 클라이언트는 JS를 돌리지 않는다. 프런트 JS를 바꿔도 깨지지 않게 부품 이름(data-target · data-bs-target · aria-controls)은 고정하지 않았다 |
| 2026-12-22 | 목표 판으로 한 번에 올린다(.venv312: Python 3.12.16 · Django 6.0.11 · Wagtail 8.1.1) | 기능 중심 테스트가 15개 중 14개를 바로 통과해 판을 나눌 필요가 없었다 |
| 2026-12-22 | wagtailfontawesome를 뺀다 — 공개 화면의 Font Awesome 4.7 CSS · 글꼴은 같은 주소(`/static/wagtailfontawesome/…`)로 `bakerydemo/static/`에 옮기고, 관리 화면 아이콘은 Wagtail 내장 아이콘으로 바꾼다 | 1.2.1이 `pkg_resources` · `wagtail.core`를 import해 새 판에서 기동이 막힌다. 화면 HTML과 아이콘은 그대로 |
| 2026-12-22 | contrib.modeladmin(6.0에서 제거) 대신 SnippetViewSetGroup으로 같은 관리 메뉴 묶음(Bread Categories · Bakery Misc)을 만든다 | 관리 화면은 범위 밖이지만 import 실패로 기동이 막힌다. 같은 모델의 @register_snippet은 두 번 등록되지 않게 뺐다 |
| 2026-12-22 | 예제 데이터(fixture)를 새 모델 꼴로 바꾼다: wagtailsearch.query → wagtailsearchpromotions, permission_type → permission, form_data 문자열 → JSON, 페이지 locale = 1 | 새 판에서 loaddata가 실패한다. 데이터 값은 그대로(diff 151줄) |
| 2026-12-22 | K7 「bread」 검색의 Bagel은 원본 버그로 보고 기대값을 고친다(사람이 승인) | 원본 2.16 SQLite 검색이 이미지 39 「Rye Bread」와 빵 페이지 39 Bagel을 섞었다(`notes/analysis.md`). 새 판은 버그가 고쳐졌다 |
| 2026-12-22 | 실제 DB를 올렸다(백업 `../bakerydemodb.before`) — 마이그레이션 뒤 없어진 검색어 기록 5건 · 일별 히트 5건을 백업에서 새 표로 옮기고 update_index(72개) | 5.0에서 search_promotions로 옮겨진 표를 한 번에 올리면 이관 단계를 건너뛴다 |
