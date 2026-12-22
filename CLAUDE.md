# bakerydemo — 2022년 원본을 현행 판으로 올린다

Wagtail 공식 예제 빵집 사이트(bakerydemo 64a1021, 2022-04-11)를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 유저가 쓰는 화면과 외부 연동 API(`/api/v2/`)만 다룬다(관리 화면 `/admin/`은 범위 밖).

| 무엇 | 어디 |
|---|---|
| 요청 · 지킬 기능 | `notes/request.md` · `notes/keep.md`(K1~K15) |
| 차이 분석 · 문제 기록 | `notes/gap.md` · `notes/problems.md` |
| 검증 기준(완료 기준 · 변경 범위) | `harness/CONTRACT.md` |
| 내가 내린 판단 | `notes/decisions.md` |
| 기능 중심 테스트 · 기대값 | `tests/` · `tests/expected/` |

- 기준점 태그: `legacy-start`(원본) · `harness-ready`(하네스) · `tests-baseline`(테스트 — 돌아올 곳)
- 기대값 = 2022년 원본(`legacy-start` · `.venv`)이 실제로 낸 출력이다. 「옳은 동작」이 아니라 「지금 동작」을 지킨다(원본의 버그도 지키고 표시만 한다).

## 실행 명령

가상환경을 활성화하지 않고 Python을 경로로 부른다. 명령은 이 `bakerydemo` 폴더(저장소 맨 위)에서 한 줄에 하나씩 친다(`cd … &&` · `;` · `&&`로 잇지 않는다).

| 하는 일 | 원본(`.venv`, Python 3.10) | 올린 뒤(`.venv312`, Python 3.12) |
|---|---|---|
| 서버 | `.venv/bin/python manage.py runserver 8040` | `.venv312/bin/python manage.py runserver 8040` |
| 테스트 | `.venv/bin/python manage.py test tests` | `.venv312/bin/python manage.py test tests` |
| 경고까지 보며 테스트 | `.venv/bin/python -Wa manage.py test tests` | `.venv312/bin/python -Wa manage.py test tests` |
| Django 점검 | `.venv/bin/python manage.py check` | `.venv312/bin/python manage.py check` |
| 빠진 마이그레이션 | `.venv/bin/python manage.py makemigrations --check --dry-run` | 같은 꼴 |
| 설치된 판 | `python3 ../setup/kituv.py pip list -p .venv` | `.venv312/bin/python -m pip show wagtail django` |

- 새 가상환경: `../.tools/python/cpython-3.12.16-macos-aarch64-none/bin/python3.12 -m venv .venv312` (Windows는 교안 표기)
- 실제 DB(`bakerydemodb`)를 바꾸기 전에 저장소 밖에 복사한다: `cp bakerydemodb ../bakerydemodb.before`. git은 가상환경과 DB를 되돌리지 않는다.

## 폴더 규칙

| 폴더 · 파일 | 역할 | Claude가 해도 되는 일 |
|---|---|---|
| `notes/` | 기록: 요청 · 체크리스트 · 차이 분석 · 문제 · 판단 · 보고 | 묻지 않고 쓴다 |
| `tests/expected/` | 원본이 낸 기대값 | **고치지 않는다**(만들 때 한 번만, 사람이 허락한 때) |
| `tests/` | 기능 중심 테스트 | 테스트를 만들 때만 쓴다. `tests-baseline` 태그 뒤로 고치지 않는다 |
| `harness/` | 검증 기준 `CONTRACT.md` | 사람이 승인한 때만 쓴다 |
| `requirements/` · `requirements.txt` | 의존성 | 묻고 고친다 |
| `.claude/` | 권한 · 스킬 | 묻고 고친다 |
| `bakerydemo/` | 앱 코드 · 템플릿 · 마이그레이션 | 올리기 단계에서만 고친다 |
| `.venv/` · `../setup/` · `../.tools/` | 원본 가상환경 · 셋업 | 고치지 않는다 |

## 공통 규칙

- 목표 판으로 **한 번에** 올린다(새 가상환경 `.venv312`). 원본 `.venv`와 태그 `legacy-start`는 그대로 둔다. 실패가 많아 원인을 가릴 수 없으면 `tests-baseline`으로 돌아가 판을 나눠 올리자고 제안한다.
- 테스트가 실패하면 **테스트와 기대값은 그대로 두고** 앱 코드 · 설정 · 의존성을 고친다. 새 판이 원본과 다른 결과를 내고 원인이 앱 코드가 아니면 멈추고 사람에게 묻는다.
- 고칠 때는 원인에 직접 관련된 코드만 고친다. 테스트 데이터 값에 맞춘 분기나 상수를 넣지 않는다.
- 사람이 내린 판단은 까닭과 함께 `notes/decisions.md`에 한 줄씩 적는다.
- 커밋과 태그는 사람이 한다. Claude는 `git commit` · `git tag` · `git push` · `git reset --hard` · `git clean`을 하지 않는다.
- 패키지 설치 · 가상환경 만들기 · 실제 DB 마이그레이션은 할 때마다 묻는다.
- 답과 보고는 한국어로 쓴다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사람이 판단할 것 1~3줄
- 테스트 결과는 명령 출력에서만 옮긴다(`Ran N tests` · `OK`/`FAILED`). 직접 확인하지 못한 것은 「추측」이라고 쓴다.
