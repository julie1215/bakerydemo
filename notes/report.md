# 전후 비교 보고 — 완료 조건 확인 (고치지 않고 확인만)

2026-12-08. 원본 = `legacy-start`(e6ce35a) · `.venv` · 올리기 전 DB. 지금 = `modernize`(98082f8) · `.venv312` · 올린 실제 DB.
참고: `notes/request.md` · `notes/keep.md` · `notes/decisions.md` · 기대값 `bakerydemo/tests/`(`api_snapshot.json` · `pages_snapshot.json` · `test_keep.py`).
「유저 영향」 칸: 유저가 보는 결과가 달라졌으면 **달라짐**. 받아들일지는 사람이 정한다.

## 1. 판

| 구성 | 원본 | 지금 | 근거 (명령 → 출력) |
|---|---|---|---|
| Python | 3.10.22 | 3.12.16 | `.venv\Scripts\python.exe -c "...sys.version"` → `Python 3.10.22` / `.venv312\Scripts\python.exe --version` → `Python 3.12.16` |
| Wagtail | 2.16.3 | 8.1.1 | importlib → `wagtail 2.16.3` / `pip show wagtail` → `Version: 8.1.1` |
| Django | 4.0.10 | 6.0.11 | importlib → `Django 4.0.10` / `pip show django` → `Version: 6.0.11` |

결과: 목표(Wagtail 8.1 · Django 6 · Python 3.12)에 맞다. 원본 `.venv`도 그대로다.

## 2. 기능 중심 테스트

| 항목 | 원본 | 지금 | 근거 |
|---|---|---|---|
| 테스트 수 | 19 (`4740577`) → 20 (`baseline`, `PageTextTests` 추가) | 20 | `.venv312 ... manage.py test bakerydemo.tests --settings=bakerydemo.settings.test --keepdb -v 2` → `Found 20 test(s).` · `Ran 20 tests` · `OK` |
| 통과 | 20/20 (`baseline` 시점 `.venv` 실행 `Ran 20 tests` · `OK`, 이 대화 기록 — 지금 다시 돌리지 않음: 실제 DB가 8.1 형식이라 원본으로는 못 돈다) | 20/20 | 위 `-v 2` 출력, 20줄 모두 `... ok` |
| 건너뛴 테스트 | 0 | 0 | 출력에 `skipped` 없음 |
| 줄어든 테스트 | — | 없음 (20 = 20) | 위 |
| 기대값 변경 | — | 1곳: `test_keep.py:147` bread 검색에서 Bagel 뺌 (판단 2) | `git diff baseline -- bakerydemo/tests bakerydemo/settings/test.py` |
| 지원 중단 경고 | — | 0건 (`ResourceWarning`만, Wagtail 라이브러리 안) | `-Wa ... test` 출력에서 `DeprecationWarning`/`RemovedIn` 0줄 |

## 3. 화면 — `notes/keep.md` 줄마다

| keep.md 줄 | 원본 | 지금 | 유저 영향 | 근거 |
|---|---|---|---|---|
| 메뉴 6개 순서 · 링크 · 모든 메뉴 화면 200 | 맞음 | 맞음 | 같음 | `MenuTests.test_top_menu_order_and_targets ... ok` |
| 로고 · 검색창 · ☰ 단추 HTML | 있음 | 있음 | 같음 | `MenuTests.test_logo_search_box_and_menu_button_on_every_page ... ok` |
| 좁은 창에서 ☰로 메뉴가 열림 | 열림 (사람 확인) | 열림 (사람 확인, `.venv312` 서버) | 같음 | 사람이 브라우저로 확인 — 테스트로는 못 봄 |
| 꼬리말 · 빵부스러기 아이콘 | 보임 | 보임 (사람 확인) | 같음 | 사람 확인 · `/static/wagtailfontawesome/css/fontawesome.css` 200 |
| 블로그 목록 최신순 | 맞음 | 맞음 | 같음 | `BlogTests.test_index_lists_posts_newest_first ... ok` |
| 태그 8개 | 맞음 | 맞음 | 같음 | `BlogTests.test_index_shows_all_tags ... ok` |
| 태그 필터 yeast 3 · soda 1 | 맞음 | 맞음 | 같음 | `BlogTests.test_tag_keeps_only_its_posts ... ok` |
| 없는 태그 → 목록으로 302 | 맞음 | 맞음 | 같음 | `BlogTests.test_unknown_tag_goes_back_to_index ... ok` |
| 글 상세 | 맞음 | 맞음 | 같음 | `BlogTests.test_post_detail ... ok` |
| 빵 목록 원산지 · 종류 11개 | 맞음 | 맞음 | 같음 | `BreadTests.test_list_shows_origin_and_type_per_bread ... ok` |
| 빵 상세 원산지 · 종류 | 맞음 | 맞음 | 같음 | `BreadTests.test_detail_shows_origin_and_type ... ok` |
| 매장 목록 · 상세 6곳 | 맞음 | 맞음 | 같음 | `LocationTests.test_all_locations_open ... ok` |
| 영업시간 | 맞음 | 맞음 | 같음 | `LocationTests.test_opening_hours ... ok` |
| 영업 상태 문구 (화 · 목 버그 포함) | 맞음 | 맞음 | 같음 | `LocationTests.test_open_status_message ... ok` |
| 검색 bread | 빵 2 + 글 4 | 빵 1 + 글 4 | **달라짐** — Bagel이 빠짐 (판단 2, 사람이 받아들임) | `SearchTests.test_finds_posts_breads_and_locations ... ok` (바뀐 기대값으로) |
| 검색 yeast · reykjavik | 1 · 1 | 1 · 1 | 같음 | 위 테스트 |
| 검색 결과 없음 | No results found | 같음 | 같음 | `SearchTests.test_no_results ... ok` |
| 문의 폼 필드 · 목적 | 맞음 | 맞음 | 같음 | `ContactTests.test_form_fields ... ok` |
| 문의 보내면 감사 화면 | 맞음 | 맞음 | 같음 | `ContactTests.test_submit_shows_thanks ... ok` |
| 공개 페이지 30개의 보이는 글자(본문 포함) | 기준 | 같음 | 같음 | `PageTextTests.test_page_text_unchanged ... ok` |

## 4. 외부 연동 API · 데이터

| 항목 | 원본 | 지금 | 유저 영향 | 근거 |
|---|---|---|---|---|
| `/api/v2/` 응답 72개 (항목 이름 · 값) | 기준 | 같음 | 같음 | `ApiTests.test_responses_unchanged ... ok` |
| `limit` 최대 20 | 400 | 400 | 같음 | `ApiTests.test_limit_max_20 ... ok` |
| 페이지 (전체 · 공개) | 31 · 30 | 31 · 30 | 같음 | 실제 DB 읽기 전용 → `{'wagtailcore_page': 31, ...}` · `live pages 30`, `DataTests ... ok` |
| 이미지 | 37 | 37 | 같음 | 위 → `'wagtailimages_image': 37` |
| 문서 · 문의 · 태그 | 0 · 1 · 13 | 0 · 1 · 13 | 같음 | 위 |

## 5. 커밋

| 항목 | 결과 | 근거 |
|---|---|---|
| 기준점 태그 | `legacy-start`(e6ce35a) · `baseline`(2839caf) | `git log --oneline --decorate` |
| 올린 커밋 | `98082f8` (`modernize`, `origin/modernize`) | 위 |
| 남은 변경 | 없음 (이 보고 · 판단 기록 · CLAUDE.md 수정 전 기준) | `git status --short` → 출력 없음 |
| 원격 | GitHub `julie1215/bakerydemo`, 기본 브랜치 `modernize` | `git ls-remote origin`, `gh repo view` |

## 직접 확인하지 못한 줄과 볼 방법

| 줄 | 왜 못 봤나 | 사람이 볼 방법 |
|---|---|---|
| 원본 테스트를 지금 다시 돌린 결과 | 실제 DB가 8.1 형식이라 원본 `.venv`로는 못 돈다 | `git worktree add ..\legacy baseline` 뒤 그 폴더에 `bakerydemodb-legacy`를 `bakerydemodb`로 두고 `.venv`로 테스트 |
| ☰ · 아이콘 | 클릭 · 눈으로 보는 것 | `.venv312` 서버에서 좁은 창 ☰ 클릭, 꼬리말 아이콘 비교 (이미 사람이 봄) |
| PostgreSQL에서의 StreamField | SQLite만 씀 | 운영에 올릴 때 (판단 4 · 9) |
| Docker 빌드 | 범위 밖 | 운영에 올릴 때 |

## 결론

완료 조건 넷(판 · 유저 기능 · API와 데이터 · 커밋)이 모두 참이다. 유저가 보는 결과가 달라진 줄은 하나 — bread 검색에서 Bagel이 빠진 것 — 이고, 사람이 받아들였다(판단 2).
