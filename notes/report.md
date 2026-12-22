# 전후 비교 보고 — bakerydemo 2022 → Wagtail 8.1 · Django 6 · Python 3.12

**결론:** 판 · 데이터 · 커밋은 완료 조건에 왔다. 기능 중심 테스트 15개 중 14개가 통과한다. 남은 1개(K7 검색)는 원본 버그가 새 판에서 고쳐져 생긴 차이다. 사람이 기대값 수정을 승인했고, 기대값 파일 수정만 남았다.

| 구분 | 원본(`legacy-start` · `.venv`) | 지금(`f4ef861` · `.venv312`) | 같나 | 근거(명령 출력) |
|---|---|---|---|---|
| Python | 3.10.22 | 3.12.16 | 목표 달성 | `.venv312/bin/python --version` |
| Django | 4.0.10 | 6.0.11 | 목표 달성 | `pip show django` |
| Wagtail | 2.16.3 | 8.1.1 | 목표 달성 | `pip show wagtail` |
| 기능 중심 테스트 | `Ran 15 tests` · `OK` | `Ran 15 tests` · `FAILED (failures=1)` — `test_k7_search` | 14/15 | `manage.py test tests` (건너뜀 0, 수 그대로) |
| 테스트 · 기대값 파일 | — | `tests-baseline`과 같다 | 같음 | `git diff --cached --quiet tests-baseline -- tests` |
| Django 점검 · 마이그레이션 | — | `System check identified no issues` · `No changes detected` | — | `manage.py check` · `makemigrations --check --dry-run` |
| 지원 중단 경고 | — | Wagtail · Django 경고 없음(ResourceWarning만) | — | `-Wa manage.py test tests` |
| 실제 DB 페이지 · 이미지 | 31 · 37 | 31 · 37 | 같음 | `sqlite3` count — 백업 `../bakerydemodb.before` |
| 실제 DB 문의 · 검색어 기록 | 문의 2 · 검색어 5 · 일별 히트 5 | 2 · 5 · 5 | 같음 | 마이그레이션 뒤 백업에서 이관 |
| 화면 | 17개 주소 응답 | 같은 17개 주소가 같은 코드(200 · 404)로 응답, API total_count 30 | 같음 | `.venv312` 서버 + `curl` |
| 커밋 | `legacy-start` | `harness-ready` · `tests-baseline` 태그와 올린 커밋 `f4ef861` | — | `git log --oneline` · `git tag` |

## keep.md 줄마다

| K | 결과 | 유저가 보는 결과가 달라졌나 |
|---|---|---|
| K1~K6 · K8~K15 | 통과 | 아니다 |
| K7 검색 | 실패 — 「bread」 검색 결과에서 「Bread: Bagel」 한 줄이 빠진다 | **그렇다** — 원본 버그(이미지 39 「Rye Bread」와 빵 페이지 39 Bagel이 섞임, `notes/analysis.md`)가 새 판에서 고쳐진 것. 사람이 기대값 수정을 승인했다 |

## 남은 것 · 사람이 볼 것

1. `tests/expected/pages.json`의 `/search/?q=bread` 줄에서 「Bread」「Bagel」 두 줄을 빼고, 테스트 15/15를 확인한 뒤 커밋한다. 이 파일은 권한 파일의 deny가 막고 있다.
2. 좁은 화면의 ☰ 메뉴(K2)는 브라우저에서 직접 눌러 본다. 테스트는 단추와 스크립트 파일이 있는지까지만 본다.
3. 운영 의존성(`requirements/production.txt`: elasticsearch 5.5.3 · boto3 등)은 이번 범위(유저 화면 · API) 밖이라 올리지 않았다.
