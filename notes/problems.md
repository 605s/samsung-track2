# 문제 기록 (초안) — bakerydemo → Wagtail 8.1 / Django 6.0 / Python 3.12

근거는 `notes/gap.md`의 행 번호(G-…)와 file:line이다. 「추측」은 gap.md와 같은 뜻이다(직접 확인하지 못함).
확인 명령은 CLAUDE.md 규칙에 맞춰 bakerydemo 폴더에서 한 줄에 하나씩 친다.

## 함께 풀어야 하는 묶음

| 묶음 | 문제 | 왜 같이 풀어야 하나 |
|---|---|---|
| **A. 판 체인** | P1 · P2 · P3 · P4 · P5 | 하나만 올리면 pip 해석이 실패한다. Wagtail 8.1은 Django ≥5.2와 Python ≥3.11을 요구하고, Django 6.0은 Python ≥3.12와 debug-toolbar ≥6.2를 요구하며, Willow 1.12는 Pillow ≥11.3을 요구한다. |
| **B. 기동** | P6 · P7 · P8 · P9 | 셋 중 하나라도 남으면 훅 import나 템플릿 태그가 실패해 **모든 화면**이 500이 된다(추측: 훅 경로). 이 묶음을 다 풀어야 K 테스트가 돌아간다. |
| **C. 마이그레이션** | P10 · P11 · P12 | 옛 마이그레이션 import를 고치고(P10), StreamField를 변환하고(P11), form_data를 변환해야(P12) `migrate`와 `makemigrations --check`가 통과한다. |
| **D. 검색** | P13 · P14 | import를 고쳐도 색인이 비면 K7이 실패하고, 색인이 있어도 import가 깨지면 500이 난다. |
| **E. 예제 데이터** | P15 (+ P13의 Query 모델) | fixture가 옛 모델(wagtailsearch.query)과 옛 필드를 담고 있다. P13에서 정한 모델 위치와 맞춰야 한다. |

---

## P1. Python 3.10에서는 목표 판을 설치할 수 없다 〔묶음 A〕

- **문제**: Wagtail 8.1은 Python ≥3.11, Django 6.0은 Python 3.12 이상을 요구한다. 원본 .venv는 3.10.22다. 배포 설정도 옛 판을 가리킨다(runtime.txt는 3.10.2, Dockerfile은 3.9).
- **근거**: gap G-P1. `.venv/bin/python -V`. runtime.txt:1. Dockerfile:1. 호환표 https://docs.wagtail.org/en/latest/releases/upgrading.html#compatible-django-python-versions
- **완료 상태**: `.venv312`의 Python이 3.12.x다.
- **확인 방법**: `.venv312/bin/python --version` → `Python 3.12.16`

## P2. Django 고정값 `>=4.0,<4.1` 〔묶음 A〕

- **문제**: Wagtail 8.1은 Django ≥5.2를 요구하는데 requirements/base.txt가 Django를 4.0으로 묶어 둔다.
- **근거**: gap G-P2. requirements/base.txt:1
- **완료 상태**: requirements/base.txt가 Django 6.0.x를 허용하고, 설치된 판이 6.0.x다.
- **확인 방법**: `.venv312/bin/python -m pip show django` → `Version: 6.0.*`

## P3. Wagtail 고정값 `>=2.16,<2.17` 〔묶음 A〕

- **문제**: 목표 판인 8.1이 범위 밖이다. 공식 권고는 기능판을 하나씩 올리는 것이고, CLAUDE.md 규칙은 한 번에 올리는 것이다. 이 충돌은 사람이 정해야 한다(아래 「사람이 정할 것」 1).
- **근거**: gap G-P3. requirements/base.txt:3. upgrading.html#upgrade-process
- **완료 상태**: wagtail 8.1.x가 설치돼 있다.
- **확인 방법**: `.venv312/bin/python -m pip show wagtail` → `Version: 8.1.*`

## P4. Pillow 9.5.0은 Willow 1.12와 Python 3.12에 맞지 않는다 〔묶음 A〕

- **문제**: 이미지 렌디션(홈, 갤러리, 빵 카드)을 만들 수 없거나 설치가 실패한다. Willow 1.12의 pillow extra는 `Pillow>=11.3.0`이다.
- **근거**: gap G-P4. pip list `pillow 9.5.0`. PyPI willow 1.12.0
- **완료 상태**: Pillow 11.3 이상이 설치돼 있고, 이미지가 나오는 K11 · K12 테스트가 통과한다.
- **확인 방법**: `.venv312/bin/python -m pip show pillow`, `.venv312/bin/python manage.py test tests` (test_k11_home, test_k12_gallery가 OK)

## P5. django-debug-toolbar `<4`는 Django 6.0과 함께 설치할 수 없다 〔묶음 A · 묶음 B와도 엮임〕

- **문제**: Django 6.0을 지원하는 첫 판은 6.2.0이다. 프로젝트는 base 설정과 urls에서 debug_toolbar를 무조건 불러오므로, 이 패키지가 없거나 깨지면 기동이 실패한다.
- **근거**: gap G-P6, G-C12. requirements/base.txt:5. settings/base.py:66,78. urls.py:5,24
- **완료 상태**: 둘 중 하나다. (가) debug-toolbar ≥6.2가 설치되고 `check`가 통과한다. (나) 개발 설정으로 옮겨 운영에서는 빠진다. 어느 쪽인지는 사람이 정한다.
- **확인 방법**: `.venv312/bin/python manage.py check` → `System check identified no issues`

## P6. wagtailfontawesome 1.2.1이 Wagtail 5 이상과 최신 setuptools에서 import되지 않는다 〔묶음 B〕

- **문제**: `wagtail_hooks.py`가 `pkg_resources`(setuptools 82에서 제거)와 `wagtail.core`(Wagtail 5.0에서 제거)를 import한다. 1.2.1 이후 판은 없다. 이 패키지를 빼면 공개 화면이 쓰는 `{% fontawesome_css %}` 태그와 Font Awesome 4.7 CSS도 함께 사라진다(P7).
- **근거**: gap G-P5. 휠 `wagtailfontawesome/wagtail_hooks.py:2,11`. setuptools v82.0.0 NEWS. settings/base.py:65
- **완료 상태**: INSTALLED_APPS에 import가 깨지는 앱이 없고, 모든 공개 화면이 200을 낸다(K1, K15 테스트 통과).
- **확인 방법**: `.venv312/bin/python manage.py check`, 서버를 띄워 `/`, `/breads/`, `/about/`을 본다.

## P7. 공개 화면 아이콘이 wagtailfontawesome의 CSS에 기대고 있다 〔묶음 B · P6과 같이〕

- **문제**: 모든 화면의 head에서 `{% load wagtailfontawesome %}{% fontawesome_css %}`를 쓴다. 패키지를 빼면 TemplateSyntaxError가 나서 전 화면이 깨진다. 남겨 둬도 P6 때문에 기동이 실패한다. 아이콘이 빠지면 K13 위치 표시의 Home(`fa fa-home`, 글자는 hidden)이 보이지 않는다.
- **근거**: gap G-T1, G-T2. includes/head.html:30-31. tags/breadcrumbs.html:11
- **완료 상태**: head.html이 이 패키지 없이 Font Awesome CSS를 불러온다(정적 파일 복사 또는 다른 경로). /about/에 Home 아이콘과 「About」이 원본처럼 보인다.
- **확인 방법**: `.venv312/bin/python manage.py test tests` (test_k13_standard_page OK). 서버 `/about/` 화면에서 집 모양 아이콘을 눈으로 확인한다.

## P8. `wagtail.contrib.modeladmin`이 6.0에서 제거됐다 〔묶음 B〕

- **문제**: INSTALLED_APPS와 base/wagtail_hooks.py가 modeladmin을 import한다. 관리 화면은 범위 밖이지만 import가 실패하면 기동 자체가 막힌다.
- **근거**: gap G-C3. settings/base.py:57. base/wagtail_hooks.py:1-2,71-72. https://docs.wagtail.org/en/latest/releases/6.0.html
- **완료 상태**: 셋 중 하나다. (가) wagtail-modeladmin 2.5 사용. (나) SnippetViewSet으로 교체. (다) 메뉴 그룹 삭제. 어느 쪽이든 `check`가 통과한다. 선택은 사람이 한다.
- **확인 방법**: `.venv312/bin/python manage.py check`. 서버 `/admin/`에 로그인되는지(관리 화면 기능 자체는 범위 밖).

## P9. 앱 코드의 `wagtail.core`, `edit_handlers`, 특수 패널 import 〔묶음 B〕

- **문제**: 모든 models.py, blocks.py, urls.py, navigation_tags.py, search/views.py, load_initial_data.py가 Wagtail 5.0에서 제거된 경로를 import한다. 그러면 기동이 실패한다. INSTALLED_APPS의 `'wagtail.core'`도 같은 문제다.
- **근거**: gap G-C1, G-C2. urls.py:9. base/blocks.py:3. base/models.py:8-19. blog/models.py:13-18. breads/models.py:7-14. locations/models.py:9-13. search/views.py:5. base/templatetags/navigation_tags.py:3. base/management/commands/load_initial_data.py:8. settings/base.py:60
- **완료 상태**: 프로젝트 코드에 `wagtail.core`, `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 0건이고, `check`가 통과한다.
- **확인 방법**: `grep -rnE "wagtail\.core|edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" bakerydemo --include=*.py` → 결과 없음. `.venv312/bin/python manage.py check`

## P10. 마이그레이션 파일이 `wagtail.core`를 import한다 〔묶음 C〕

- **문제**: Wagtail 5.0 이상에서는 `migrate`, `makemigrations`, `test`(테스트 DB를 만들 때)가 마이그레이션 모듈을 불러들이다 ImportError로 실패한다.
- **근거**: gap G-D1. base/migrations/0001_initial.py:8-9, 0002_auto_20170329_0055.py:6-7. blog/migrations/0001_initial.py:10-11, 0003:6-7. breads/migrations/0001_initial.py:8-9, 0003:6-7. locations/migrations/0001_initial.py:9-10, 0003:6-7
- **완료 상태**: 마이그레이션 파일에 `wagtail.core`가 0건이고, 마이그레이션 그래프를 읽을 수 있다.
- **확인 방법**: `grep -rn "wagtail.core" bakerydemo --include=*.py` → 결과 없음. `.venv312/bin/python manage.py showmigrations` → 오류 없음

## P11. StreamField 7개를 JSON으로 바꾸는 마이그레이션 〔묶음 C〕

- **문제**: 현재 StreamField는 text 열이고 `use_json_field`가 없다. 8.1에서는 StreamField가 항상 JSONField이므로 새 AlterField 마이그레이션이 필요하다. 이것이 없으면 `makemigrations --check`가 실패한다. 실제 DB에서는 SQLite가 테이블 7개를 재작성한다. 이 마이그레이션이 본문을 바꾸지 않는지는 확인해야 한다(추측: 형식만 바뀐다).
- **근거**: gap G-C5, G-D2. base/models.py:124,174,306,350. blog/models.py:70. breads/models.py:101. locations/models.py:142. sqlite `base_homepage.body text`
- **완료 상태**: 새 마이그레이션이 커밋돼 있고, `makemigrations --check --dry-run`이 `No changes detected`를 낸다. 홈, 블로그, 빵, 매장, About 본문이 원본과 같다.
- **확인 방법**: `.venv312/bin/python manage.py makemigrations --check --dry-run`. `.venv312/bin/python manage.py test tests` (K3, K5, K6, K11, K13 OK)

## P12. 문의 제출 form_data가 text에서 JSONField로 바뀐다 〔묶음 C〕

- **문제**: Wagtail 3.0의 wagtailforms 마이그레이션이 열 형식을 바꾼다. 실제 DB의 문의 2건이 보존되는지, 새로 보낸 문의가 저장되는지 확인해야 한다.
- **근거**: gap G-D3. sqlite `wagtailforms_formsubmission.form_data text`, 2행. https://docs.wagtail.org/en/stable/releases/3.0.html#replaced-form-data-textfield-with-jsonfield-in-abstractformsubmission
- **완료 상태**: 문의를 보내면 감사 화면이 뜨고 1건이 늘어난다. 실제 DB를 마이그레이션한 뒤에도 기존 2건의 form_data가 dict로 읽힌다.
- **확인 방법**: `.venv312/bin/python manage.py test tests` (test_k8_contact_form OK). 실제 DB 마이그레이션 뒤 `sqlite3 -readonly bakerydemodb "select count(*), json_valid(form_data) from wagtailforms_formsubmission group by 2"` → `2|1`

## P13. 검색 화면이 `wagtail.search.models.Query`를 import한다 〔묶음 D · 묶음 E〕

- **문제**: Query 모델은 5.0에서 search_promotions로 옮겨졌다. 이 import가 실패하면 /search/가 500이 난다. 실제 DB의 검색어 일별 히트 5행은 `copy_daily_hits_from_wagtailsearch`를 돌리지 않으면 옮겨지지 않는다. 한 번에 올리면 이 명령을 돌릴 기회가 없을 수 있다(추측).
- **근거**: gap G-C4, G-D4. search/views.py:6,38,41. sqlite query 5행, querydailyhits 5행. https://docs.wagtail.org/en/stable/releases/5.0.html#wagtailsearch-query-migration
- **완료 상태**: `/search/?q=bread`가 200을 내고 원본과 같은 결과를 보인다. 검색어 기록을 보존할지는 사람이 정하고, 그 결정을 decisions.md에 적는다.
- **확인 방법**: `.venv312/bin/python manage.py test tests` (test_k7_search OK). 서버 `/search/?q=bread`, `/search/?q=reykjavik`

## P14. 검색 색인이 다시 만들어지지 않으면 K7 결과가 비어 보인다 〔묶음 D〕

- **문제**: 7.2부터 검색은 django-modelsearch가 맡는다. 기존 색인 72행이 그대로 쓰이는지는 확인하지 못했다(추측). 색인이 비면 「No results found」가 나온다.
- **근거**: gap G-D5, G-C6. sqlite indexentry 72행. https://docs.wagtail.org/en/latest/releases/7.2.html
- **완료 상태**: 실제 DB에서 `update_index`를 돌린 뒤 /search/?q=bread의 결과가 원본(K7)과 같다.
- **확인 방법**: `.venv312/bin/python manage.py update_index` (실제 DB를 복사한 뒤 실행). 서버 `/search/?q=bread`

## P15. 예제 fixture가 Wagtail 8.1에서 loaddata되지 않는다 〔묶음 E〕

- **문제**: 기능 테스트 15개가 모두 이 fixture를 loaddata한다. 그래서 fixture가 실패하면 **K1–K15 테스트 전부가 오류**가 된다. `load_initial_data`로 새로 깔 때도 같은 문제가 난다. 원인은 네 가지다.
  - (a) `wagtailsearch.query` / `querydailyhits` 모델이 없다.
  - (b) `grouppagepermission.permission_type` 필드가 6.0에서 제거됐다.
  - (c) page 행에 locale_id가 없다. 7.3부터 명시가 필요하다.
  - (d) form_data가 문자열이라 JSONField에 이중으로 인코딩될 수 있다(추측).
- **근거**: gap G-D6. bakerydemo/base/fixtures/bakerydemo.json:1133-1190. tests/support.py:81-95. https://docs.wagtail.org/en/stable/releases/5.1.html#grouppagepermission-now-uses-django-s-permission-model. https://docs.wagtail.org/en/latest/releases/7.3.html
- **완료 상태**: `.venv312`에서 테스트 DB를 만들 때 fixture 오류가 없다. 페이지 31개와 이미지 37개가 들어간다(K10).
- **확인 방법**: `.venv312/bin/python manage.py test tests` → `Ran 15 tests` / `OK` (test_k10_pages_and_images 포함)

## P16. 갤러리 이미지 순서가 정렬 기준 없이 DB 순서에 기대고 있다 (추측)

- **문제**: `Image.objects.filter(collection=gallery)`에 `order_by`가 없다. 실제 DB의 wagtailimages 테이블이 마이그레이션 중에 재작성되면 K12의 「원본 순서」가 바뀔 수 있다. 테스트 DB는 fixture를 pk 순서로 넣으므로 테스트에서는 드러나지 않을 수 있다.
- **근거**: gap G-C18. base/templatetags/gallery_tags.py:11
- **완료 상태**: 실제 DB를 마이그레이션한 뒤에도 /gallery/의 이미지 제목 순서가 tests/expected/pages.json의 /gallery/ 항목과 같다.
- **확인 방법**: `.venv312/bin/python manage.py test tests` (test_k12_gallery). 실제 DB로 띄운 서버의 `/gallery/` 화면을 원본 서버 화면과 나란히 비교한다.

## P17. 운영 설정의 저장소 설정과 운영 의존성 고정값 (운영 한정)

- **문제**: 두 가지다.
  - `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`는 Django 5.1에서 제거됐다. 남겨 두면 조용히 무시돼서 whitenoise와 S3/GCS 미디어가 꺼진다. 그러면 운영에서 이미지(K10–K12)가 나오지 않는다(추측).
  - requirements.txt가 production.txt를 포함한다. 그 안의 `elasticsearch==5.5.3`(6.0에서 백엔드 제거), `whitenoise<5.1`, `boto3==1.9.189`, `botocore<1.13`, `psycopg2<3` 등이 목표 판과 함께 설치되지 않는다.
- **근거**: gap G-C10, G-P8. settings/production.py:51-65,92,101,110. requirements.txt:1. requirements/production.txt:1-15
- **완료 상태**: production.py가 `STORAGES`를 쓴다. `pip install -r requirements.txt`가 Python 3.12에서 해석된다. ES를 쓸지 여부는 사람이 정한다.
- **확인 방법**: `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production .venv312/bin/python manage.py check --deploy` (추측: 환경변수 필요). `uv pip compile requirements.txt --python ../.tools/python/cpython-3.12.16-macos-aarch64-none/bin/python3`

---

## 사람이 정할 것

1. **올리는 방식**: CLAUDE.md는 「한 번에」, Wagtail 문서는 「기능판 하나씩」을 권한다. 한 번에 올리면 P13의 일별 히트 이관처럼 중간 판에서만 돌릴 수 있는 데이터 단계를 건너뛸 수 있다(추측).
2. **wagtailfontawesome 대체(P6, P7)**: Font Awesome 4.7 CSS와 폰트를 static으로 옮길지, 다른 방법을 쓸지. 관리 화면 블록 아이콘 `fa-*`(G-C13)를 SVG로 바꿀지.
3. **modeladmin 처리(P8)**: wagtail-modeladmin 패키지, SnippetViewSet, 삭제 중 하나. 관리 화면이 범위 밖이므로 가장 작은 변경을 고르면 된다.
4. **debug-toolbar 위치(P5)**와 **운영 의존성(P17)**: ES5 대신 DB 백엔드만 쓸지, ES 7/8/9로 갈지.
5. **검색어 기록 보존(P13)**: 일별 히트 5행을 옮길지 버릴지.

## 올리지 않은 줄

| gap 행 | 올리지 않은 까닭 |
|---|---|
| G-P7 django-taggit | wagtail과 함께 자동으로 올라간다. K4의 위험은 테스트(test_k4)가 잡는다. 별도 작업이 없다. |
| G-P9 django-dotenv | 업그레이드를 막는다는 증거가 없다(추측: 동작함). 기동에 실패하면 그때 올린다. |
| G-P10 pytz | 프로젝트 코드가 pytz를 쓰지 않는다. |
| G-C6 검색 백엔드 설정 `INDEX` | 남겨 두면 무시될 뿐이고 K7에 영향이 없다. 정리만 필요하다. |
| G-C7 검색 백엔드 분기 | ES를 빼도 DB 분기는 그대로다. |
| G-C8 / G-D11 DEFAULT_AUTO_FIELD | 이미 AutoField로 명시돼 있다. 지우지만 않으면 문제가 없다. P11의 확인 명령(`makemigrations --check`)이 함께 잡는다. |
| G-C9 USE_L10N | 이미 True다. 제거돼도 출력은 같다(「8 a.m.」 유지). |
| G-C11 BASE_URL | 알림 메일에만 쓰이고 K와 무관하다. |
| G-C13 관리 화면 `fa-*` 아이콘 | 관리 화면은 범위 밖이고 오류가 아니라 아이콘이 비어 보일 뿐이다. 처리 방법은 「사람이 정할 것」 2에 넣었다. |
| G-C14 `classname="full"` | 무시될 뿐 오류가 아니다. |
| G-C15 serve_preview | 관리자 미리보기만 해당되고 범위 밖이다. |
| G-C16 `@route` | 유지된다고 문서에 명시돼 있다. |
| G-C17 naive `datetime.now()` | 동작이 같다. 테스트는 이미 시각을 고정한다(decisions.md). |
| G-C19 Python 3.12 문법 | 문제가 될 코드가 없다. |
| G-T3 푸터 아이콘 | K 대상이 아니다. P7을 풀면 함께 해결된다. |
| G-T4 `{{ page.body }}` 렌더 | 변경 항목이 없다. K11 · K13 테스트가 잡는다. |
| G-T5 wagtailuserbar | 편집자에게만 보이고 공개 화면 K와 무관하다. |
| G-T6 image / pageurl / richtext | 3.0–8.1 사이에 변경 항목이 없다. |
| G-T7 폼 aria 속성 | 보이는 글자가 바뀌지 않는다. K8 테스트는 보이는 글만 비교한다. |
| G-T8 sitemap | locale이 1개이고 K와 무관하다. |
| G-F1 jQuery / bootstrap 3 취약점 | 업그레이드를 막지 않고 K2도 그대로다. 보안 판단은 이번 범위 밖이다(필요하면 따로 결정). |
| G-F2 jQuery 4 | 조건부 위험이다. JS를 바꾸지 않으면 발생하지 않는다. 바꾼다면 bootstrap과 함께 바꿔야 한다는 메모만 남긴다. |
| G-F3 / G-F4 / G-F5 메뉴 구성, IE 폴리필, 지도 | 업그레이드와 무관하다. |
| G-D7 PageRevision → Revision | 리비전이 0건이다. |
| G-D8 ReferenceIndex | 관리 화면 기능이라 범위 밖이다. |
| G-D9 API v2 | 8.1 문서가 「no changes」라고 명시한다. K9 테스트(test_k9)가 회귀를 잡는다. |
| G-D10 렌디션 품질 / 포맷 | 기존 렌디션은 재사용되고 화면 글자와 순서에는 영향이 없다. |
