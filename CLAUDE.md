# bakerydemo 현대화 — Wagtail 2.16 → 8.1

## 목표

- Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 유저 화면과 외부 연동 API(`/api/v2/`)는 그대로 둔다. 관리 화면(`/admin/`)은 범위 밖이다.
- 지킬 것: `notes/request.md`(요청) · `notes/keep.md`(확인한 체크리스트). 완료 기준: `harness/CONTRACT.md`.
- 근거 기록: `notes/gap.md`(차이 분석) · `notes/problems.md`(풀 문제).
- 태그: `legacy-start` = 2022 원본. `baseline` = 테스트 · 하네스를 커밋한 기준점(사람이 단다). 둘 다 옮기지 않는다.

## 실행

가상환경은 활성화하지 않고 Python 경로로 부른다. 셸은 이미 이 저장소에 있다 — 명령 앞에 `cd`를 붙이지 않고, 한 줄에 명령 하나만 친다(`;` · `&&`로 잇지 않는다).
아래는 PowerShell 표기다. Git Bash에서는 `.venv/Scripts/python.exe`처럼 `/`로 쓴다.

| 가상환경 | 무엇 | 규칙 |
|---|---|---|
| `.venv312` | **지금 쓰는 가상환경**: Python 3.12 · Wagtail 8.1 · Django 6.0 | 설치는 묻는다 |
| `.venv` | 원본: Python 3.10 · Wagtail 2.16 · Django 4.0 (pip 없음). 실제 DB가 8.1 형식이라 이제 이 DB로는 못 돈다 | 바꾸지 않는다. 원본을 돌릴 때는 `baseline` 작업 트리와 `bakerydemodb-legacy`로 |

| 하는 일 | 명령 |
|---|---|
| 서버 | `.\.venv312\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ (설치하기 전에 끈다. 검색하면 실제 DB에 기록된다) |
| 기능 중심 테스트 | `.\.venv312\Scripts\python.exe manage.py test bakerydemo.tests --settings=bakerydemo.settings.test --keepdb` |
| 경고까지 보며 테스트 | `.\.venv312\Scripts\python.exe -Wa manage.py test bakerydemo.tests --settings=bakerydemo.settings.test --keepdb` |
| Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` |
| 빠진 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| 판 보기 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` |

- 테스트는 실제 DB `bakerydemodb`를 `bakerydemodb-test`로 복사해 쓴다. 실제 DB는 읽기만 한다.
- 실제 DB 백업(올리기 전): `bakerydemodb-legacy`.

## 폴더

| 폴더 · 파일 | Claude가 해도 되는 일 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `bakerydemo/tests/` · `bakerydemo/settings/test.py` | 테스트와 기대값(`api_snapshot.json` 포함). 고치지 않는다 |
| `bakerydemo/` 나머지 (코드 · 템플릿 · 마이그레이션 · 설정) | 올리기에 필요한 만큼 고친다. 고칠 때마다 사람이 확인한다 |
| `requirements/` · `runtime.txt` · `Dockerfile` · `harness/` · `.claude/` · `CLAUDE.md` | 묻고 고친다 |
| `.venv/` · `bakerydemodb` · `bakerydemodb-legacy` · `..\bakerydemodb.before` | 바꾸지 않는다. 실제 DB 올리기는 사람이 맡길 때만 한다 |
| `..\setup\` · `..\optional-skills\` · `..\.tools\` | 키트. 고치지 않는다 |

## 공통 규칙

- 목표 판으로 한 번에 올린다. 판을 나눠 올릴지는 사람이 정한다 — 막히면 멈추고 묻는다.
- 테스트가 실패하면 앱 코드를 고친다. 테스트와 기대값은 그대로 둔다. 앱 코드로 풀리지 않으면 멈추고 묻는다.
- 테스트 데이터에 맞춘 분기나 상수를 넣지 않는다. 원인에 직접 관련된 코드만 고친다.
- 레거시 동작은 버그여도 그대로 둔다(예: 매장 화 · 목 영업 상태). 고칠지는 사람이 정한다.
- `notes/problems.md`의 「올리지 않은 줄」은 건드리지 않는다.
- 임시 스크립트 · 파일을 저장소에 두지 않는다.
- 커밋 · 태그 · push는 사람이 한다.
- 답과 보고는 한국어로 쓴다.

## 보고 틀

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사람이 판단할 것 1~3줄
- 테스트 결과는 명령 출력의 요약 줄(`Ran N tests` · `OK` / `FAILED (...)`)을 그대로 붙인다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 스킬 규칙

- 위치 `.claude/skills/<이름>/SKILL.md`. 머리말에 `name`(폴더 이름) · `description` · `model: opus` · `effort: medium`. 사람이 부르는 스킬은 `disable-model-invocation: true`.
- 부를 때 붙이는 내용은 본문의 `<입력>$ARGUMENTS</입력>`으로 받아 자료로 읽는다.
- 이 파일의 규칙은 스킬에 다시 적지 않고 「CLAUDE.md의 …를 따른다」고 가리킨다.
