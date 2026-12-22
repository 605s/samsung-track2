# 일부러 깨 보기 — 기능 중심 테스트가 버그를 잡는가

원본 `.venv`에서 K 줄마다 그 결과를 만드는 앱 코드에 버그를 **하나씩** 넣고 `manage.py test tests`를 돌린 뒤 `git restore`로 되돌렸다. 끝난 뒤 `git status`에 앱 파일 변경 없음.

| K | 넣은 버그 (파일: 바꾼 것) | 결과 |
|---|---|---|
| K1 | `templates/tags/top_menu.html`: 메뉴 글자를 대문자로 | FAIL (failures=22) |
| K2 | `templates/includes/header.html`: ☰ 단추의 `data-target`을 없는 id로 | FAIL (failures=1) |
| K3 | `blog/models.py`: 글 순서 `-date_published` → `date_published` | FAIL (failures=1) |
| K4 | `blog/models.py`: 태그로 거르지 않음 | FAIL (failures=1) |
| K5 | `templates/breads/breads_index_page.html`: 원산지 자리에 종류 | FAIL (failures=1) |
| K6 | `templates/locations/location_page.html`: 영업 상태 조건 뒤집기 | FAIL (failures=1) |
| K7 | `search/views.py`: 매장 검색 결과를 비움 | FAIL (failures=1) |
| K8 | `templates/base/form_page_landing.html`: 감사 문구 빼기 | FAIL (failures=1) |
| K9 | `api.py`: images 엔드포인트 등록 빼기 | FAIL (failures=1) |
| K11 | `templates/base/home_page.html`: 제목을 seo_title로 | FAIL (failures=1) |
| K12 | `templates/tags/gallery.html`: 이미지 제목을 소문자로 | FAIL (failures=1) |
| K13 | `templates/tags/breadcrumbs.html`: 위치 표시 한 칸 빼기 | FAIL (failures=7) |
| K14 | `templates/includes/pagination.html`: 비활성 previous 글자 → prev | FAIL (failures=2) |
| K15 | `templates/404.html`: 제목 글자 바꾸기 | FAIL (failures=1) |
| K10 | (데이터 수 — 앱 코드 버그로 만들 수 없다. 예제 데이터의 페이지 · 이미지 수를 테스트가 직접 센다) | 해당 없음 |

- 처음 K14 버그는 `has_previous` 쪽(페이지가 하나라 그려지지 않는 분기)에 넣어 PASS였다 — 결과가 같은 버그(동등 뮤테이션)라 화면에 그려지는 분기로 옮겨 다시 넣었다.
- 결과: 앱 코드 버그 14개 중 14개를 잡았다.
