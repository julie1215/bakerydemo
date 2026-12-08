# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로

올리기 전에 쓴 한 장이다. 아래 「완료 기준」이 모두 참이면 끝이다.
요청: `notes/request.md` · 체크리스트: `notes/keep.md` · 근거: `notes/gap.md` · 풀 문제: `notes/problems.md`

## 목표

| 구성 | 지금 (`.venv`) | 올린 뒤 (`.venv312`) |
|---|---|---|
| Python | 3.10.22 | 3.12.x |
| Django | 4.0.10 | 6.0.x |
| Wagtail | 2.16.3 | 8.1.x |
| 나머지 의존성 | 2022 고정본 | Wagtail 8.1 · Django 6이 받는 판 (`notes/gap.md` 「목표가 요구하는 범위」) |

- 기대값은 원본(`legacy-start`)이 2026-12-08에 실제로 낸 출력이다. 레거시 버그(매장 화 · 목 영업 상태)도 기대값에 든다.

## 유지할 기능

테스트: `bakerydemo/tests/test_keep.py` (클래스.메서드). 기대값: 테스트 안의 값과 `bakerydemo/tests/api_snapshot.json`(API 응답 72개) · `bakerydemo/tests/pages_snapshot.json`(공개 페이지 30개의 보이는 글자, 시계 월 12:00 고정).

| 기능 (`notes/keep.md`) | 테스트 |
|---|---|
| 메뉴: 위 메뉴 6개 순서와 링크, 모든 메뉴 화면이 열린다 | `MenuTests.test_top_menu_order_and_targets` |
| 메뉴: 화면마다 로고 · 검색창 · ☰ 단추가 있다 | `MenuTests.test_logo_search_box_and_menu_button_on_every_page` |
| 메뉴: 좁은 화면에서 ☰를 누르면 메뉴가 열린다 | 테스트 없음 — 브라우저로 확인 (클릭이 필요) |
| 블로그: 글 목록이 발행일 최신순 | `BlogTests.test_index_lists_posts_newest_first` |
| 블로그: 태그 8개가 보인다 | `BlogTests.test_index_shows_all_tags` |
| 블로그: 태그를 누르면 그 태그의 글만 남는다 (yeast 3 · soda 1) | `BlogTests.test_tag_keeps_only_its_posts` |
| 블로그: 없는 태그는 목록으로 돌아간다 | `BlogTests.test_unknown_tag_goes_back_to_index` |
| 블로그: 글 상세가 열린다 | `BlogTests.test_post_detail` |
| 빵: 목록 카드마다 원산지 · 종류 (11개) | `BreadTests.test_list_shows_origin_and_type_per_bread` |
| 빵: 상세에 원산지 · 종류 | `BreadTests.test_detail_shows_origin_and_type` |
| 매장: 목록과 상세 6곳이 열린다 | `LocationTests.test_all_locations_open` |
| 매장: 요일별 영업시간 | `LocationTests.test_opening_hours` |
| 매장: 영업 상태 문구 (월 낮 open, 밤 · 일 · 화 closed) | `LocationTests.test_open_status_message` |
| 검색: 맞는 글 · 빵 · 매장이 나온다 | `SearchTests.test_finds_posts_breads_and_locations` |
| 검색: 없으면 「No results found」 | `SearchTests.test_no_results` |
| 문의: 폼 필드 5개와 목적 3가지 | `ContactTests.test_form_fields` |
| 문의: 보내면 감사 화면 | `ContactTests.test_submit_shows_thanks` |
| API: `/api/v2/` 응답 72개의 항목 이름과 값이 그대로 | `ApiTests.test_responses_unchanged` |
| API: limit 최대 20 | `ApiTests.test_limit_max_20` |
| 데이터: 페이지 31 · 이미지 37 · 문서 0 · 문의 1 · 태그 13 (실제 DB) | `DataTests.test_real_db_counts` |
| 데이터: 공개 페이지 30개의 보이는 글자(본문 포함)가 그대로 | `PageTextTests.test_page_text_unchanged` |

## 완료 기준

명령은 PowerShell, 저장소 맨 위에서.

| # | 확인 | 명령 | 기대하는 결과 |
|---|---|---|---|
| 1 | 판 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe --version` | wagtail 8.1.x · Django 6.0.x · Python 3.12.x |
| 2 | 기능 | `.\.venv312\Scripts\python.exe manage.py test bakerydemo.tests --settings=bakerydemo.settings.test --keepdb` | `Ran 20 tests` · `OK` |
| 3 | 점검 | `.\.venv312\Scripts\python.exe manage.py check` | `System check identified no issues` |
| 4 | 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | `No changes detected` |
| 5 | ☰ | `.venv312`로 서버를 켜고 좁은 창에서 ☰ 클릭 | 메뉴가 열린다 |
| 6 | 테스트 · 기대값 그대로 | `git diff baseline -- bakerydemo/tests bakerydemo/settings/test.py` | 아래 예외 한 곳만 |
| 7 | 원본 그대로 | `py -3.12 ..\setup\kituv.py pip list -p .venv` · `git diff legacy-start..baseline --stat`는 테스트 · 하네스 · notes만 | wagtail 2.16.3 · Django 4.0.10 |
| 8 | 실제 DB | 실제 DB를 올린 뒤 2번 명령 (`DataTests`가 실제 DB를 센다) | 페이지 31 · 이미지 37 그대로 |
| 9 | 커밋 | `git status` · `git log --oneline` | 셋업이 만든 파일(`.venv*` · DB · 미디어) 없이 깨끗하고, 올린 결과가 커밋됨 |

### 완료 기준 6번의 예외 (사람이 정함, 2026-12-08)

- `bakerydemo/tests/test_keep.py:147`: `bread` 검색 기대값에서 `/breads/bagel/`을 뺐다. Bagel 글자에는 "bread"가 없고, 원본은 색인에 남은 옛 제목(`wagtailsearch_indexentry` id 29 `'Rye Bread'`)이 맞아서 냈다. 근거: `notes/keep.md` 검색 절, `notes/review-upgrade.md`.

## 변경 범위

| 고친다 | 고치지 않는다 |
|---|---|
| `requirements/` · `runtime.txt` · `Dockerfile` (묻고) | `bakerydemo/tests/` (테스트 · `api_snapshot.json`) · `bakerydemo/settings/test.py` |
| `bakerydemo/` 앱 코드 · 템플릿 · 마이그레이션 · `settings/base.py` · `settings/dev.py` · `urls.py` | `.venv/` (원본 가상환경) |
| 새 가상환경 `.venv312` (만들기 · 설치는 묻고) | 실제 DB `bakerydemodb`(사람이 맡길 때만) · `bakerydemodb-legacy` · `..\bakerydemodb.before` |
| `notes/` | `notes/problems.md` 「올리지 않은 줄」: `settings/production.py` · `requirements/production.txt` · IE8 JS · 관리 화면 아이콘 · 화 · 목 버그 |
| | 키트: `..\setup\` · `..\optional-skills\` · `..\.tools\` |
