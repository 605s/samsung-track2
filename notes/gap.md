# 갭 분석 — bakerydemo: Wagtail 2.16.3 / Django 4.0.10 / Python 3.10 → Wagtail 8.1 / Django 6.0 / Python 3.12

작성 2026-12-22. 이 문서를 만들면서 코드 변경, 설치, 마이그레이션 실행은 하지 않았다. DB는 `sqlite3 -readonly`로만 열었다.
경로는 bakerydemo 폴더 기준이다. 「추측」이라고 적은 줄은 코드나 문서에서 직접 확인하지 못한 것이다.

## 현재 상태 근거 (직접 확인)

- 설치 목록(`python3 ../setup/kituv.py pip list -p .venv`): wagtail 2.16.3, django 4.0.10, pillow 9.5.0, willow 1.4.1, wagtailfontawesome 1.1.4, django-debug-toolbar 3.8.1, django-taggit 2.1.0, djangorestframework 3.15.1, pytz 2026.6, setuptools 81.0.0
- SQLite: .venv 3.53.1, Python 3.12.16 쪽 3.54.1. JSON1은 SQLite 3.38부터 기본 내장이다.
- DB(`bakerydemodb`, 읽기 전용 조회):

  | 대상 | 개수 / 값 |
  |---|---|
  | 페이지 | 31, 모두 live |
  | 이미지 | 37 |
  | 렌디션 | 53 |
  | 문의 제출(formsubmission) | 2 |
  | wagtailsearch_query | 5 |
  | wagtailsearch_querydailyhits | 5 |
  | wagtailsearch_indexentry | 72 |
  | pagerevision | 0 |
  | locale | 1 |
  | wagtailcore 마지막 마이그레이션 | 0066 |
  | wagtailforms_formsubmission.form_data 열 타입 | `text` |
  | base_homepage.body 열 타입 | `text` |

- fixture(`bakerydemo/base/fixtures/bakerydemo.json`, 252건): 다음 모델과 필드가 들어 있다.
  - wagtailsearch.query 3건, wagtailsearch.querydailyhits 3건
  - wagtailforms.formsubmission 1건. form_data는 **문자열**로 들어 있다.
  - wagtailcore.grouppagepermission 6건. **permission_type 필드**를 쓴다.
  - wagtailcore.page 31건. **locale 필드가 없다.**

## 올리는 경로 제약 (공식 호환표)

근거: https://docs.wagtail.org/en/latest/releases/upgrading.html#compatible-django-python-versions

| Wagtail | Django | Python |
|---|---|---|
| 2.16 (현재) | 3.2, 4.0 | 3.7–3.10 |
| 3.0 | 3.2, 4.0 | 3.7–3.10 |
| 4.0 / 4.1 LTS / 4.2 | 3.2, 4.0, 4.1 | 3.7–3.11 (4.0은 3.10까지) |
| 5.0 / 5.1 | 3.2, 4.1, 4.2 | 3.7(5.1은 3.8)–3.11 |
| 5.2 LTS | 3.2, 4.1, 4.2, 5.0 | 3.8–3.12 |
| 6.0–6.2 | 4.2, 5.0 | 3.8–3.12 |
| 6.3 LTS / 6.4 | 4.2, 5.0, 5.1, 5.2 | 3.9–3.13 |
| 7.0 LTS / 7.1 | 4.2, 5.1, 5.2 | 3.9–3.13 |
| 7.2 | 4.2, 5.1, 5.2, 6.0 | 3.10–3.14 |
| 7.3 | 4.2, 5.2, 6.0 | 3.10–3.14 |
| 7.4 LTS | 5.2, 6.0 | 3.10–3.14 |
| 8.0 | 5.2, 6.0, 6.1 | 3.10–3.14 |
| **8.1** | **5.2, 6.0, 6.1** | **3.11–3.15** |

같은 문서의 권고는 두 가지다.
- 「We recommend upgrading one feature release at a time」. 이유로 「makemigrations … is liable to fail if too many schema changes happen in one go」를 든다.
- 「carrying out upgrades to Django and Python as a separate step from upgrading Wagtail」.

이 제약으로 정해지는 시점은 다음과 같다.
- Django는 Wagtail 4.x 동안 4.1, 5.x 동안 4.2, 6.3–7.1 사이에 5.2, 7.2 이후에 6.0으로 올려야 한다.
- Python 3.12는 Wagtail 5.2 이후라야 쓸 수 있다. Django 6.0(3.12 이상)과 Wagtail 8.1(3.11 이상) 전에는 바꿔야 한다.

### 프로젝트 규칙과 공식 권고의 충돌 (사람이 판단할 것)

- CLAUDE.md 「공통 규칙」은 「목표 판으로 **한 번에** 올린다(새 가상환경 `.venv312`)」이다. 공식 문서는 기능판을 하나씩 거치라고 권고한다.
- 한 번에 올리면 다음이 걸린다.
  - 3.x–4.x 구간에서만 있던 데이터 단계를 건너뛰게 된다. 대표적인 것이 `copy_daily_hits_from_wagtailsearch`(5.0)다. 이 명령이 8.1에도 남아 있는지는 확인하지 않았다(추측: 없을 가능성).
  - 그러면 검색어 일별 히트 5행이 옮겨지지 않을 수 있다(G-D4).
  - StreamField는 5.0 문서에 「except migrations created before Wagtail 5.0」이라고 돼 있다. 그래서 옛 마이그레이션을 그대로 두고, 8.1에서 makemigrations로 AlterField를 한 번에 만들어도 될 것으로 본다(추측).
- CLAUDE.md에 따라 관리 화면(`/admin/`)은 범위 밖이다. 그래도 G-C3(modeladmin)은 **기동 자체를 막는다**. 그래서 범위 밖이더라도 손대야 한다.

## 갭 표

막나 / 깨질 위험 등급:
- **막힘**: 설치나 기동, migrate가 실패한다.
- **높음**: K 기능 화면이 500이 나거나 데이터가 사라진다.
- **중간**: 결과가 달라질 수 있다.
- **낮음**: 정리만 필요하다.
- **없음**: 영향을 확인했지만 없다.

### 패키지

| 구분 | 항목 | 막나/깨질 위험 | 근거 | 관련 K |
|---|---|---|---|---|
| 패키지 | G-P1 Python 3.10 → 3.12 | **막힘**. wagtail 8.1.x는 Python ≥3.11, Django 6.0은 3.12/3.13/3.14만 지원한다. 현재 .venv는 3.10.22다. | 위 호환표. wagtail 8.1.1 PyPI requires_python >=3.11. https://docs.djangoproject.com/en/6.0/releases/6.0/ 「supports Python 3.12, 3.13, and 3.14」. 명령 `.venv/bin/python -V` → 3.10.22. runtime.txt:1 `python-3.10.2`, Dockerfile:1 `FROM python:3.9-slim` | 전부 |
| 패키지 | G-P2 Django 4.0 → 6.0 | **막힘**. requirements/base.txt:1 `Django>=4.0,<4.1`. wagtail 8.1은 Django>=5.2를 요구한다. Wagtail 2.16은 Django 4.0까지만 된다. 그래서 한 번에 못 올리고 Wagtail 단계마다 Django를 함께 올려야 한다. | requirements/base.txt:1. 호환표. PyPI wagtail 8.1.1 `Django>=5.2` | 전부 |
| 패키지 | G-P3 Wagtail 2.16 → 8.1 | **막힘**. requirements/base.txt:3 `wagtail>=2.16,<2.17`. 공식 권고는 기능판(feature release)을 하나씩 거치는 것이다. 3.0부터 8.1까지 약 20단계이고, 단계마다 makemigrations와 migrate가 필요하다. | requirements/base.txt:3. upgrading.html#upgrade-process | 전부 |
| 패키지 | G-P4 Pillow 9.5.0 | **막힘**. willow 1.12의 pillow extra가 `Pillow>=11.3.0`을 요구한다. Django 6.0 문서는 Python 3.12와 맞는 첫 판을 Pillow 10.1.0으로 든다. Pillow는 base.txt에 고정돼 있지 않고 간접 설치된 것이다. | pip list `pillow 9.5.0`. PyPI willow 1.12.0 extras. https://docs.djangoproject.com/en/6.0/releases/6.0/ (Pillow 10.1.0) | K10, K11, K12 |
| 패키지 | G-P5 wagtailfontawesome 1.1.4 → 1.2.1 | **막힘(기동)**. 마지막 판 1.2.1(2020)의 `wagtail_hooks.py:2`가 `from pkg_resources import parse_version`을 쓴다. pkg_resources는 setuptools 82.0.0에서 제거됐다. 같은 파일 `:11`의 `from wagtail.core import hooks`는 Wagtail 5.0에서 제거됐다. 폴백인 `wagtail.wagtailcore`도 없다. 그래서 훅을 불러들이는 순간 ImportError가 난다. 훅은 페이지 서비스(before_serve_page 등)에서도 불린다. 따라서 공개 화면 전체가 500이 될 것으로 본다(이 마지막 단계는 추측). uv 해석이 통과한 것은 메타데이터(`wagtail>=1.4.0`)만 본 결과다. | 휠 압축 해제 후 확인: `wagtailfontawesome/wagtail_hooks.py:2,11`. setuptools NEWS v82.0.0 「pkg_resources has been removed」. https://docs.wagtail.org/en/stable/releases/5.0.html#removal-of-deprecated-features. 설정 base.py:65 | 전부, K13 |
| 패키지 | G-P6 django-debug-toolbar 3.8.1 (`>=3.2,<4`) | **막힘**. Django 6.0 분류자가 붙은 첫 판은 6.2.0이다. 최신 9.0.0은 Django>=5.2를 요구한다. 지금 고정값으로는 Django 6.0과 함께 설치할 수 없다. | requirements/base.txt:5. PyPI django-debug-toolbar 6.2.0 / 9.0.0 | 전부 (base.py:66,78, urls.py:5,24 에서 무조건 import) |
| 패키지 | G-P7 django-taggit 2.1.0 | 중간. Wagtail 4.0 문서는 Django 4.1을 쓸 때 django-taggit 3.0.0 이상이 필요하다고 한다. 이 패키지는 wagtail 의존성으로 같이 올라간다. 태그 정렬(`sorted(set(tags))`)이 그대로 동작하는지는 확인하지 않았다(추측). | https://docs.wagtail.org/en/stable/releases/4.0.html#django-4-1-support. blog/models.py:218 | K4 |
| 패키지 | G-P8 production.txt 고정값 | **막힘(운영 설치)**. requirements.txt:1이 `-r requirements/production.txt`이므로 기본 설치 경로에 운영 의존성이 들어간다. 문제가 되는 고정값은 아래와 같다. | requirements.txt:1. requirements/production.txt:1-15. 해당 PyPI 페이지 | 운영(K 직접 영향 없음) |

G-P8에 들어가는 production.txt 고정값:
- `elasticsearch==5.5.3`: Wagtail 6.0에서 ES5/6 백엔드가 제거됐다. https://docs.wagtail.org/en/latest/releases/6.0.html
- `whitenoise<5.1`: Django 6.0을 지원하는 것은 6.11 이상이다.
- `django-storages<1.9`: 최신 1.14.6도 Django 6.0 지원을 선언하지 않았다(추측: 동작은 할 가능성).
- `boto3==1.9.189`, `botocore<1.13`
- `psycopg2<3`: Django 6.0은 psycopg2 2.9.9 이상이 필요하다.
- `dj-database-url==0.4.1`, `django_cache_url==2.0.0`, `django-redis==5.2.0`

| 구분 | 항목 | 막나/깨질 위험 | 근거 | 관련 K |
|---|---|---|---|---|
| 패키지 | G-P9 django-dotenv 1.4.1 | 낮음(추측). 2017년 이후 갱신이 없고 Python 3.12 분류자도 없다. 단순한 모듈이라 동작할 가능성이 높지만 확인하지 않았다. | manage.py:5,9. wsgi.py:12,16. PyPI django-dotenv 1.4.2 | 기동 |
| 패키지 | G-P10 pytz | 낮음. Django 5.0에서 pytz 지원이 제거됐다. 프로젝트 코드는 pytz를 쓰지 않는다(`grep -rn pytz` 결과 없음). 2.16의 의존성으로 설치돼 있었을 뿐이다. | https://docs.djangoproject.com/en/5.0/releases/5.0/ 「Support for pytz timezones is removed」 | 없음 |

### 코드

| 구분 | 항목 | 막나/깨질 위험 | 근거 | 관련 K |
|---|---|---|---|---|
| 코드 | G-C1 `wagtail.core.*` import | **막힘**. Wagtail 3.0에서 이름이 바뀌었고(shim 유지) 5.0에서 제거됐다. | 사용 위치는 아래 목록. https://docs.wagtail.org/en/stable/releases/3.0.html#changes-to-module-paths. 5.0.html#removal-of-deprecated-features | 전부 |
| 코드 | G-C2 `wagtail.admin.edit_handlers`와 특수 패널 | **막힘**. StreamFieldPanel, ImageChooserPanel, SnippetChooserPanel은 5.0에서 제거됐다. FieldPanel로 바꿔야 한다. | 사용 위치는 아래 목록. 3.0.html#id1, 5.0.html#removal-of-deprecated-features | 전부 (models import 실패) |
| 코드 | G-C3 `wagtail.contrib.modeladmin` | **막힘**. 5.1에서 deprecated, 6.0에서 제거됐다. 대안은 외부 패키지 wagtail-modeladmin 2.5.0(Wagtail>=7, 8 지원)이나 SnippetViewSet이다. 훅 import가 실패하면 G-P5와 같은 방식으로 전체가 영향을 받는다(추측). | base.py:57. base/wagtail_hooks.py:1-2,24-72. https://docs.wagtail.org/en/latest/releases/6.0.html (Removal of ModelAdmin app). PyPI wagtail-modeladmin 2.5.0 | 관리 화면(Bread Categories, Bakery Misc). K 직접 영향은 없지만 기동에는 영향 |
| 코드 | G-C4 `wagtail.search.models.Query` | **높음**. 5.0에서 `wagtail.contrib.search_promotions.models`로 옮겨졌다. 6.0 문서는 「no longer part of the wagtail.search module」이라고 한다. 이 import가 실패하면 /search/ 전체가 500이 된다. 옮긴 뒤에도 `Query.get().add_hit()` API는 그대로다. | search/views.py:6,38,41. https://docs.wagtail.org/en/stable/releases/5.0.html#wagtailsearch-query-migration. 6.0.html#query-model-moved-to-wagtail-contrib-search-promotions | **K7** |
| 코드 | G-C5 StreamField `use_json_field` | **막힘**. 3.0에서 인자가 추가됐다. 5.0부터는 「StreamField definitions must include use_json_field=True (except migrations created before Wagtail 5.0)」. 그래서 3.x–4.x 구간에서 `use_json_field=True`를 붙이고 makemigrations와 migrate를 해야 한다. 6.0부터는 인자가 필요 없다. 대상 StreamField는 7개다. | base/models.py:124,174,306,350. blog/models.py:70. breads/models.py:101. locations/models.py:142. https://docs.wagtail.org/en/stable/releases/3.0.html#use-json-field-argument-added-to-streamfield. 6.0.html#streamfield-no-longer-requires-use-json-field-true | K3, K5, K6, K8, K10, K11, K13 |
| 코드 | G-C6 `wagtail.search.backends.database` 설정 | 낮음. 이 백엔드 경로 자체는 유지된다. 7.2부터 검색은 django-modelsearch가 맡는다(「no configuration changes required to most existing projects」). `'INDEX': 'bakerydemo'`는 ES/OpenSearch 외에는 「no longer used and can be removed」다. | base.py:179-184. https://docs.wagtail.org/en/latest/releases/7.2.html | K7 |
| 코드 | G-C7 search/views.py의 백엔드 분기 | 낮음. `settings.WAGTAILSEARCH_BACKENDS['default']['BACKEND']`에 `'elasticsearch'`가 들어 있는지로 분기한다. ES5를 없애면 DB 분기만 남는다. 동작은 바뀌지 않는다. | search/views.py:17 | K7 |
| 코드 | G-C8 DEFAULT_AUTO_FIELD | 없음(유지해야 함). Django 6.0에서 기본값이 BigAutoField로 바뀌었다. base.py:91에 AutoField가 명시돼 있으므로 이 줄을 **지우면 안 된다**. 지우면 프로젝트 앱 id 컬럼을 바꾸는 마이그레이션이 생긴다(추측). | base.py:91. https://docs.djangoproject.com/en/6.0/releases/6.0/ (DEFAULT_AUTO_FIELD) | K10 |
| 코드 | G-C9 USE_L10N | 낮음. 5.0에서 설정이 제거됐다. 남겨 두면 무시된다. 지역화는 항상 켜지는데 이미 True였으므로 출력이 바뀌지 않는다. en 로캘 `TIME_FORMAT='P'`라서 「8 a.m.」 표기도 같다. | base.py:152. https://docs.djangoproject.com/en/5.0/releases/5.0/ 「The USE_L10N setting is removed」 | K6 (영향 없음) |
| 코드 | G-C10 STATICFILES_STORAGE / DEFAULT_FILE_STORAGE | 중간(운영). 4.2에서 deprecated, 5.1에서 제거됐다. 남겨 두면 무시된다. 그러면 whitenoise 압축/manifest와 S3/GCS 미디어 저장소가 조용히 꺼진다. 운영에서는 이미지가 로컬 경로로 나간다(추측). `STORAGES`로 옮겨야 한다. | production.py:92,101,110. https://docs.djangoproject.com/en/5.1/releases/5.1/ | 운영 K10, K11, K12 |
| 코드 | G-C11 BASE_URL | 낮음. 3.0에서 `WAGTAILADMIN_BASE_URL`로 이름이 바뀌었고 5.0부터는 인식하지 않는다. 알림 메일 링크에만 영향이 있다. | dev.py:8. production.py:34. https://docs.wagtail.org/en/stable/releases/3.0.html#base-url-setting-renamed-to-wagtailadmin-base-url | 없음 |
| 코드 | G-C12 debug_toolbar를 base 설정과 urls에서 무조건 사용 | 중간. 운영(production.py는 base를 상속)에도 debug_toolbar가 깔린다. 최신 판에서 DEBUG=False일 때 urls include나 검사(check) 동작이 어떤지는 확인하지 않았다(추측). INTERNAL_IPS가 주석 처리돼 있어서(base.py:31-33) 지금은 화면에 나타나지 않는다. | base.py:66,78. urls.py:5,24 | 전부(기동) |
| 코드 | G-C13 Admin 아이콘 `fa-*` | 낮음(관리 화면만). 6.0에서 아이콘 폰트가 제거됐다(「any direct usage of this needs to be converted to SVG icons」). 블록과 메뉴 아이콘이 비어 보이게 된다. 공개 화면에는 영향이 없다. | base/blocks.py:48,59,66. wagtail_hooks.py:43,51,64. https://docs.wagtail.org/en/latest/releases/6.0.html | 없음 |
| 코드 | G-C14 `FieldPanel(classname="full")` | 낮음. 4.0에서 지원이 없어졌다. 그냥 무시된다. | base/models.py:128 외 다수. https://docs.wagtail.org/en/stable/releases/4.0.html#panel-customizations | 없음 |
| 코드 | G-C15 BlogIndexPage `serve_preview` 재정의 | 낮음(추측). 4.0에서 preview와 serve가 분리됐다. 영향은 관리자 미리보기뿐이다. | blog/models.py:200-202. 4.0.html#changes-to-page-serve-and-page-serve-preview-methods | 없음 |
| 코드 | G-C16 RoutablePageMixin `@route` 정규식 | 없음. 4.0 문서에 「there are no immediate plans to remove the route decorator」라고 돼 있다. | blog/models.py:181-182. 4.0.html#optional-replacement-for-regex-only-route-decorator-for-routablepagemixin | K4 |
| 코드 | G-C17 LocationPage.is_open의 naive `datetime.now()` | 없음(동작 동일). USE_TZ=True, TIME_ZONE=UTC는 그대로다. 다만 K6의 영업 상태 문구는 실행 시각에 따라 달라지므로, 테스트할 때 시각을 고정해야 한다. | locations/models.py:185-197 | K6 |
| 코드 | G-C18 갤러리 이미지 순서 | 중간(추측). `Image.objects.filter(collection=gallery)`에는 `order_by`가 없다. 지금 순서는 SQLite가 행을 돌려주는 순서(대개 rowid)에 의존한다. 업그레이드 중 wagtailimages 테이블이 재구성되면(SQLite AlterField는 테이블을 복사한다) 순서가 달라질 수 있다. | base/templatetags/gallery_tags.py:11 | **K12** |
| 코드 | G-C19 app 코드의 Python 3.12 호환 | 없음. `from __future__ import unicode_literals`는 무해하다. distutils나 imp 사용은 없다(grep). | base/models.py:1. blog/models.py:1 | 없음 |

G-C1 `wagtail.core.*` import 위치:
- urls.py:9
- base/blocks.py:3
- base/models.py:16-17
- blog/models.py:14-15
- breads/models.py:10-11
- locations/models.py:9,11
- search/views.py:5
- base/templatetags/navigation_tags.py:3
- base/management/commands/load_initial_data.py:8
- base.py:60 (`'wagtail.core'` in INSTALLED_APPS)

G-C2 `edit_handlers`와 특수 패널 위치:
- base/models.py:8-19, 60, 130, 253, 262, 265, 321, 357-358
- blog/models.py:13, 16, 18, 38, 82-83, 156
- breads/models.py:7-8, 14, 127-128, 174
- locations/models.py:10, 13, 124, 169-170

### 템플릿

| 구분 | 항목 | 막나/깨질 위험 | 근거 | 관련 K |
|---|---|---|---|---|
| 템플릿 | G-T1 `{% load wagtailfontawesome %}{% fontawesome_css %}` | **높음**. 공개 화면 아이콘(Font Awesome 4.7)을 이 패키지의 static CSS로 불러온다. 템플릿 태그 코드 자체는 Wagtail import가 없어서 동작한다. 하지만 G-P5 때문에 패키지를 빼면 이 태그도 사라져 TemplateSyntaxError가 난다. base.html → head.html 경로라 **모든 화면**이 영향을 받는다. | includes/head.html:30-31. 1.2.1 휠 `templatetags/wagtailfontawesome.py:8-18` | 전부 |
| 템플릿 | G-T2 브레드크럼의 Home 아이콘 | 중간. 브레드크럼의 Home은 `fa fa-home` 아이콘이고 글자 「Home」은 `class="hidden"`으로 숨겨져 있다. Font Awesome CSS가 빠지면 Home 표시가 보이지 않게 된다. | tags/breadcrumbs.html:11 | **K13** |
| 템플릿 | G-T3 푸터 아이콘 | 낮음. `fa-github`, `fa-twitter`, `fa-link`는 G-T1과 같은 원인으로 영향을 받는다. | includes/footer.html:9-27 | 없음 |
| 템플릿 | G-T4 `{{ page.body }}` StreamField 렌더 | 낮음. 7.4에서 include_block 출력에 `w-block-<name>` 클래스가 추가됐다. 이 템플릿들은 `{{ page.body }}`를 쓰므로 블록 템플릿 렌더 결과에는 영향이 없을 것으로 본다(추측). | base/standard_page.html:10. blog/blog_page.html:33. locations/location_page.html:82. https://docs.wagtail.org/en/latest/releases/7.4.html | K11, K13 |
| 템플릿 | G-T5 `{% wagtailuserbar %}` | 없음(공개 화면 기준). 4.2부터 Web Component로 그려진다. 로그인한 편집자에게만 보이고 jQuery와 충돌하지 않는다(추측). | base.html:1,8. https://docs.wagtail.org/en/stable/releases/4.2.html#wagtail-userbar-as-a-web-component | 없음 |
| 템플릿 | G-T6 `{% image %}`, `{% pageurl %}`, `|richtext` | 없음. 3.0–8.1 upgrade considerations에 변경 항목이 없다(에이전트 조사 「not found」). 7.3에서 새 JPEG 렌디션 품질이 85에서 76으로 바뀌었다. 기존 렌디션 53개는 그대로 쓴다. | 템플릿 다수. https://docs.wagtail.org/en/latest/releases/7.3.html | K11, K12 |
| 템플릿 | G-T7 문의 폼 렌더 | 낮음. `{{ field.label_tag }}{{ field }}`는 유지된다. Django 5.0–5.2부터 위젯에 `aria-describedby`와 `aria-invalid` 속성이 붙는다. 보이는 글자에는 영향이 없다. | base/form_page.html:37-48. https://docs.djangoproject.com/en/5.0/releases/5.0/ (Forms) | K8 |
| 템플릿 | G-T8 sitemap | 낮음. 8.1부터 i18n이 켜져 있으면 모든 로캘의 페이지가 포함된다. 지금 locale은 1개다. Django 5.0에서는 request 없이 만들 때 프로토콜이 https로 바뀌었다. | urls.py:22. https://docs.wagtail.org/en/latest/releases/8.1.html | 없음 |

### 프런트

| 구분 | 항목 | 막나/깨질 위험 | 근거 | 관련 K |
|---|---|---|---|---|
| 프런트 | G-F1 jQuery 1.12.4 + bootstrap.js 3.3.7 | 업그레이드 자체에는 영향이 없다. 두 파일은 static에 들어 있는 정적 파일이고 Wagtail/Django 판과 무관하다. 둘 다 오래된 판이라 알려진 XSS 취약점이 있다(jQuery CVE-2019-11358, CVE-2020-11022; Bootstrap 3 CVE-2018-14040 등). 이 CVE 목록은 이번에 웹에서 대조하지 않았다(추측). | static/js/jquery-1.12.4.min.js:1. static/js/bootstrap.min.js:1-2. base.html:42-43 | K2 |
| 프런트 | G-F2 jQuery만 4로 올릴 때 | **높음(조건부)**. bootstrap 3.3.7에 판 검사 코드가 있어서 jQuery 4에서는 「requires jQuery version 1.9.1 or higher, but lower than version 4」 예외를 던진다. 그러면 ☰ 메뉴(collapse)가 열리지 않는다. | static/js/bootstrap.min.js (`b[0]>3` 검사와 그 메시지 문자열을 grep으로 확인) | **K2** |
| 프런트 | G-F3 ☰ 메뉴 구성 | 없음(JS를 유지하는 한). `data-toggle="collapse" data-target="#main-navigation" aria-label="Mobile menu"`로 되어 있어 bootstrap 3 JS에 의존한다. | includes/header.html:8,23 | K1, K2 |
| 프런트 | G-F4 html5shiv / respond.js | 없음. IE9 미만 조건부 주석 안에서만 불린다. 현대 브라우저에서는 실행되지 않으므로 지워도 화면은 같다. | includes/head.html:45-48 | 없음 |
| 프런트 | G-F5 Google Maps 스크립트 | 없음(업그레이드와 무관). 데모 키가 base.py:176에 하드코딩돼 있다. | locations/location_page.html:88-109 | K6 (지도는 K 범위 밖) |

### 데이터

| 구분 | 항목 | 막나/깨질 위험 | 근거 | 관련 K |
|---|---|---|---|---|
| 데이터 | G-D1 앱 마이그레이션 파일의 `wagtail.core` import | **막힘**. 마이그레이션 파일이 `import wagtail.core.blocks` / `wagtail.core.fields`를 쓴다. 5.0 이후에는 `migrate`, `showmigrations`, `makemigrations`가 마이그레이션 모듈을 불러들이다 ImportError로 실패한다. `wagtail updatemodulepaths`(3.0 제공)로 일괄 치환할 수 있다. | base/migrations/0001_initial.py:8-9. 0002_auto_20170329_0055.py:6-7. blog/migrations/0001_initial.py:10-11, 0003:6-7. breads/migrations/0001_initial.py:8-9, 0003:6-7. locations/migrations/0001_initial.py:9-10, 0003:6-7. https://docs.wagtail.org/en/stable/releases/3.0.html#changes-to-module-paths | K10 |
| 데이터 | G-D2 StreamField text → JSON 변환 | 중간. `use_json_field=True`를 붙이고 생기는 AlterField가 7개 테이블의 body 열을 바꾼다(지금은 `text`). SQLite에서는 테이블 재작성(복사)이 일어난다. 문서는 내용을 다시 쓴다고 하지 않는다(「converts the field to use JSONField as its internal type」). 기존 값이 유효한 JSON인지는 전수 확인하지 않았다(추측). | sqlite `base_homepage.body text`. G-C5 근거 | K3, K5, K6, K10, K11, K13 |
| 데이터 | G-D3 문의 제출 form_data text → JSONField | 중간. 3.0에서 wagtailforms 마이그레이션이 열을 JSONField로 바꾼다. 「you will now receive a Python object and not a string」. DB의 2건은 유효한 JSON 문자열이라서 보존될 것으로 본다(추측). 관리자의 제출 목록과 CSV 내보내기로 확인해야 한다. | sqlite `wagtailforms_formsubmission.form_data text`, 2행 조회. https://docs.wagtail.org/en/stable/releases/3.0.html#replaced-form-data-textfield-with-jsonfield-in-abstractformsubmission | **K8**, K10 |
| 데이터 | G-D4 검색어 기록(Query / QueryDailyHits) | **높음(데이터 손실)**. 5.0에서 모델이 search_promotions로 옮겨졌다. Query 행은 search_promotions의 0004_copy_queries 마이그레이션이 복사한다고 본다(5.1 버그수정 목록 근거, 추측). 일별 히트는 「you can run … `./manage.py copy_daily_hits_from_wagtailsearch`」라서 **수동으로 돌려야 한다**. 이 명령을 빠뜨리면 이후 단계에서 옛 테이블이 정리될 때 5행이 사라질 수 있다(추측). `wagtail.contrib.search_promotions`가 INSTALLED_APPS에 있어야 한다(현재 base.py:44에 있음). | sqlite: query 5, querydailyhits 5. https://docs.wagtail.org/en/stable/releases/5.0.html#migration-command | K7 (화면 결과에는 영향 없음, 기록 데이터) |
| 데이터 | G-D5 검색 색인(wagtailsearch_indexentry 72행) | 중간. 7.2에서 검색이 django-modelsearch로 넘어간다. 문서에서 update_index 필수 조건은 ES/OpenSearch에만 적혀 있다. DB 백엔드 색인 테이블이 그대로 이어지는지는 확인하지 못했다(추측). 색인이 비면 /search/가 「No results found」를 낸다. 각 단계 뒤에 `update_index`를 돌리는 쪽이 안전하다. | sqlite: indexentry 72, `wagtailsearch_indexentry_fts*` 테이블. https://docs.wagtail.org/en/latest/releases/7.2.html | **K7** |
| 데이터 | G-D6 fixture를 Wagtail 6.0 이상에서 loaddata | **막힘**. `load_initial_data`가 실패하는 원인이 네 가지다(아래 목록). 기능 테스트 15개도 모두 setUpTestData에서 이 fixture를 `loaddata`하고 `update_index`를 돌린다. 그래서 fixture가 실패하면 **K1–K15 테스트 전부가 오류**가 된다. | bakerydemo/base/fixtures/bakerydemo.json:1133-1190. load_initial_data.py:41. tests/support.py:81-95 (`call_command("loaddata", …)`, `update_index`) | **K1–K15 전부(테스트)**, K9, K10 |
| 데이터 | G-D7 PageRevision → Revision (4.0) | 없음. 리비전이 0건이다. | sqlite: pagerevision 0. https://docs.wagtail.org/en/stable/releases/4.0.html | K10 |
| 데이터 | G-D8 ReferenceIndex | 낮음. 4.1과 5.0 문서가 업그레이드 뒤 `rebuild_references_index` 실행을 권고한다. 관리 화면의 「사용처」 표시에만 영향이 있다. | https://docs.wagtail.org/en/stable/releases/4.1.html#rebuild-references-index-management-command | 없음 |
| 데이터 | G-D9 API v2 | 낮음. 8.1 문서는 「It remains available and supported in this release, with no changes」라고 한다. 8.2부터 deprecated 경고가 나고 9.0에서 제거된다. meta 키(type, detail_url, html_url, slug, first_published_at, locale)가 바뀐다는 항목은 3.0–8.1 사이에서 찾지 못했다. 응답 JSON은 전후로 비교해야 한다. | api.py:1-15. urls.py:23. https://docs.wagtail.org/en/latest/releases/8.1.html | **K9** |
| 데이터 | G-D10 렌디션 53개 / 이미지 37개 | 낮음. 기존 렌디션은 재사용된다. 새로 만드는 렌디션은 품질 기본값이 달라진다(7.3). 8.0부터 AVIF/WebP를 PNG로 바꾸지 않는데, 이 원본들에 해당하는지는 확인하지 않았다(추측). | sqlite: image 37, rendition 53 | K10, K11, K12 |
| 데이터 | G-D11 DEFAULT_AUTO_FIELD | G-C8 참고. 설정을 지우면 id 열을 바꾸는 마이그레이션이 생긴다(추측). | base.py:91 | K10 |

G-D6 fixture가 loaddata에서 실패하는 원인:
- (a) `wagtailsearch.query` 3건과 `wagtailsearch.querydailyhits` 3건이 들어 있다. 모델이 옮겨져서 「Invalid model identifier」가 난다(추측: 정확한 오류 문구는 확인하지 않았다).
- (b) `grouppagepermission.permission_type`이 들어 있다. 5.1에서 Django Permission 모델로 바뀌었고 6.0에서 이 필드가 제거됐다. https://docs.wagtail.org/en/stable/releases/5.1.html#grouppagepermission-now-uses-django-s-permission-model
- (c) page 행에 locale이 없다. 7.3부터 「Fixtures must now specify an explicit locale_id value」다. https://docs.wagtail.org/en/latest/releases/7.3.html
- (d) formsubmission의 form_data가 문자열이다. JSONField에 들어가면 JSON 문자열로 이중 저장될 수 있다(추측).

## 데이터가 지워지거나 바뀌는 지점 (요약)

1. **StreamField 7개 열**(G-D2): text → JSON 형식 변환. SQLite는 테이블을 재작성한다.
2. **문의 제출 2건**(G-D3): form_data 열 형식이 바뀐다(3.0).
3. **검색어 기록 5건과 일별 히트 5건**(G-D4): 5.0에서 다른 앱으로 옮겨진다. 일별 히트는 수동 명령을 돌리지 않으면 **사라진다**.
4. **검색 색인 72행**(G-D5): 7.2에서 django-modelsearch로 바뀐다. `update_index`로 다시 만들어야 할 수 있다(추측).
5. **그룹 페이지 권한 6건**: 5.1에서 Permission 모델로 옮겨진다(wagtailcore 마이그레이션이 자동 변환한다고 본다, 추측).
6. **로그 타임스탬프**: 5.1의 0088 마이그레이션이 ISO/UTC로 다시 쓴다.
7. **사전-2.10 모더레이션 요청**: 6.0에서 사라진다(「will be lost」). 리비전이 0건이라 해당 없음으로 본다.
8. **새 DB 구축**(fixture, G-D6): 그대로는 실패한다.

## 기능별 위험

- **K1 메뉴**: 높음. navigation_tags.py:3의 `wagtail.core` import, 훅 import 실패(G-P5, G-C3), fontawesome 태그(G-T1) 가운데 하나만 남아도 모든 화면이 500이 된다. 이를 고친 뒤에는 낮음이다.
- **K2 좁은 화면 메뉴**: 낮음. JS 파일을 그대로 두면 영향이 없다. jQuery만 4로 올리면 깨진다(G-F2). JS 판을 정하는 것은 사람의 결정이다.
- **K3 블로그 목록**: 낮음–중간. 정렬은 `order_by('-date_published')`(blog/models.py:172-174)로 명시돼 있다. 위험 요인은 StreamField 변환(G-C5, G-D2)과 import 수정이다.
- **K4 블로그 태그**: 중간. RoutablePage는 유지된다(G-C16). 다만 taggit 판이 오른다(G-P7). 태그 글 순서는 `order_by` 없이 PageManager의 기본 path 정렬에 의존한다(blog/models.py:207, 추측).
- **K5 빵**: 낮음. origin과 bread_type FK는 그대로다. 위험 요인은 import와 패널 수정(G-C1, G-C2)뿐이다.
- **K6 매장**: 낮음. 시각 표기 「8 a.m.」은 Django en 로캘 `TIME_FORMAT='P'`로 같다(G-C9). 영업 상태는 실행 시각에 따라 달라지므로 테스트에서 시각을 고정해야 한다(G-C17).
- **K7 검색**: 높음. Query import가 깨지고(G-C4) 검색 색인이 바뀐다(G-D5, 추측).
- **K8 문의**: 중간. form_data가 JSONField로 바뀐다(G-D3). 폼 렌더에는 aria 속성만 늘어난다(G-T7). 「1건 저장」 확인이 필요하다.
- **K9 API**: 낮음. 8.1에서 v2는 「no changes」다(G-D9). 8.2부터 deprecated다. 새 DB를 fixture로 만들 때는 G-D6가 영향을 준다.
- **K10 데이터**: 높음(과정 위험). 마이그레이션 파일 import가 막히고(G-D1), StreamField와 form_data 열 변환(G-D2, G-D3), Pillow(G-P4)가 걸린다. 페이지 31개와 이미지 37개 개수 자체가 줄어드는 마이그레이션은 문서에서 찾지 못했다.
- **K11 홈**: 낮음–중간. StreamField 렌더(G-T4), 이미지 렌디션(G-P4, G-D10), StreamField 변환(G-D2)이 걸린다.
- **K12 갤러리**: 중간(추측). 이미지 쿼리에 `order_by`가 없어서(G-C18) 테이블이 재구성되면 순서가 바뀔 수 있다.
- **K13 일반 페이지/경로**: 중간. 브레드크럼의 Home이 Font Awesome 아이콘이다(G-T2). wagtailfontawesome을 빼면 「Home ›」 표시가 사라진다.
- **K14 빵 페이지 나누기**: 낮음. Django Paginator 사용은 그대로다. Django 6.0의 orphans deprecation은 이 코드와 무관하다.
- **K15 없는 주소(404)**: 낮음. 404.html이 base.html을 상속하므로 K1과 같은 원인(G-T1 등)으로만 깨진다.
