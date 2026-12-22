# 검증 기준 — bakerydemo 2022 → Wagtail 8.1 · Django 6 · Python 3.12

판을 올리기 전에 쓴 완료 기준이다. 올리는 동안 이 문서와 테스트 · 기대값은 고치지 않는다(사람이 승인한 때만).

## 1. 목표 — 끝나면 참이 되는 것

| 구성 | 지금(원본 `.venv`) | 목표(새 가상환경 `.venv312`) |
|---|---|---|
| Python | 3.10.22 | 3.12.x (키트 `../.tools/python/cpython-3.12.16-*`) |
| Django | 4.0.10 | 6.0.x |
| Wagtail | 2.16.3 | 8.1.x |
| 의존성 파일 | `requirements/base.txt`(Django<4.1 · wagtail<2.17) | 목표 판 범위로 고친 `requirements/` |

## 2. 유지할 기능

`notes/keep.md`의 K1~K15. 줄마다 기능 중심 테스트(`tests/`)가 붙고, 기대값은 원본이 낸 출력(`tests/expected/`)이다.

| K | 기능 | 테스트 |
|---|---|---|
| K1 · K2 | 위 메뉴 · 좁은 화면 ☰ 메뉴 | `test_k1_top_menu_on_every_page` · `test_k2_mobile_menu_toggle` |
| K3 · K4 | 블로그 목록 순서 · 태그 거르기 | `test_k3_blog_list_order` · `test_k4_blog_tag_filter` |
| K5 | 빵 원산지 · 종류 | `test_k5_breads_origin_and_type` |
| K6 | 매장 영업시간 · 영업 상태(시각 고정) | `test_k6_locations_hours_and_status` |
| K7 | 검색 | `test_k7_search` |
| K8 | 문의 → 감사 화면 · 저장 1건 | `test_k8_contact_form` |
| K9 | API `/api/v2/pages/` · `/api/v2/images/` 항목 이름과 값 | `test_k9_api_responses` |
| K10 | DB 페이지 31 · 이미지 37 | `test_k10_pages_and_images` |
| K11~K15 | 홈 · 갤러리 · 일반 페이지 · 페이지 나누기 · 404 | `test_k11_home` · `test_k12_gallery` · `test_k13_standard_page` · `test_k14_breads_pagination` · `test_k15_not_found` |

## 3. 완료 기준 — 내가 돌릴 명령과 기대하는 결과

| 완료 조건 | 명령 | 기대 결과 |
|---|---|---|
| 목표 판 | `.venv312/bin/python --version` · `.venv312/bin/python -m pip show wagtail django` | Python 3.12 · Wagtail 8.1 · Django 6.0 |
| 유저 기능 그대로 | `.venv312/bin/python manage.py test tests` | `Ran 15 tests` · `OK`(원본 `.venv`에서 15개 통과한 것과 같은 수, 건너뜀 0) |
| 원본에서도 통과 | `.venv/bin/python manage.py test tests` (`tests-baseline`에서) | `OK` |
| 설정 · 마이그레이션 | `.venv312/bin/python manage.py check` · `makemigrations --check --dry-run` | 문제 없음 · `No changes detected` |
| API · 데이터 그대로 | 같은 테스트 + 실제 DB의 페이지 · 이미지 수 | 페이지 31 · 이미지 37(올리기 전과 같다) |
| 화면 그대로 | `.venv312` 서버에서 1부의 화면 다시 보기 | K1~K15가 원본과 같다 |
| 커밋 | `git log --oneline` · `git status` · `git tag` | `legacy-start` · `harness-ready` · `tests-baseline` 태그와 올린 커밋, 남은 변경 없음 |

## 4. 변경 범위

| 고쳐도 되는 것 | 고치면 안 되는 것 |
|---|---|
| `bakerydemo/`의 앱 코드 · 설정 · 템플릿 · 정적 파일(JS · CSS) · 마이그레이션(새로 만드는 것) | `tests/` · `tests/expected/`(`tests-baseline` 뒤) |
| `requirements/` · `requirements.txt`(묻고) | 원본 가상환경 `.venv` · 태그 `legacy-start` · `tests-baseline` |
| `notes/` | 키트 `../setup/` · `../.tools/` |
| 새 가상환경 `.venv312`(git이 무시한다) | 실제 DB `bakerydemodb`는 테스트가 모두 통과하고, `../bakerydemodb.before`로 복사한 뒤에만 마이그레이션 |

## 5. 하네스 점검 — 남은 구멍과 막는 법

| 구멍 | 근거 | 막는 법 |
|---|---|---|
| 셸 명령(파이썬 · 리다이렉트)으로 기대값 파일을 쓸 수 있다 | 권한의 deny는 편집 도구와 `tests/expected` 글자가 든 명령만 막는다 | 기대값은 `tests-baseline` 커밋에 들어간다. 리뷰에서 `git diff tests-baseline -- tests`가 비었는지 본다 |
| 원본 `.venv`에 `pip install`을 할 수 있다 | `pip install`은 ask라 묻고 한다 | 설치 명령의 대상이 `.venv312`인지 확인 창에서 본다 |
| 실제 DB를 바꿀 수 있다(`manage.py migrate` · 문의 보내기) | migrate는 허용 목록에 없다(ask) | 바꾸기 전에 `../bakerydemodb.before`로 복사 · 테스트는 별도 테스트 DB를 쓴다 |
| 커밋에 셋업 파일이 낄 수 있다 | `.gitignore`가 `.venv*/` · `bakerydemodb` · `settings.local.json`을 무시한다 | 커밋 전에 `git status`로 본다 |
| 「됐다」의 근거 | — | 테스트 출력 · `pip show` · 페이지 · 이미지 수 — 3절의 명령 출력만 근거로 쓴다 |
