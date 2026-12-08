# 올리기 결과와 리뷰 — Wagtail 2.16 → 8.1 · Django 4.0 → 6.0 · Python 3.10 → 3.12

2026-12-08. 기준점 `baseline`(2839caf). 새 가상환경 `.venv312`. 아직 커밋 전(작업 트리).

## 설치된 판 (`.venv312`)
Python 3.12.16 · Django 6.0.11 · wagtail 8.1.1 · wagtail-modeladmin 2.5.0 · django-taggit 6.1.0 · django-modelcluster 6.5.1 ·
djangorestframework 3.18.3 · Pillow 13.0.0 · Willow 1.12.0 · modelsearch 1.3.2 · draftjs_exporter 7.3.1 · django-debug-toolbar 9.0.0 · django-dotenv 1.4.2

원본 `.venv`: Python 3.10.22 · wagtail 2.16.3 · Django 4.0.10 · wagtailfontawesome 1.1.4 (그대로)

## 바꾼 것
| 문제 (`problems.md`) | 바꾼 파일 | 내용 |
|---|---|---|
| 1 · 2 · 3 | `requirements/base.txt` · `runtime.txt` · `Dockerfile:1,33` | 목표 판 범위, wagtailfontawesome 뺌, wagtail-modeladmin 더함, Python 3.12 |
| 4 · 5 | 앱 코드 10개 · 옛 마이그레이션 8개 | `wagtail updatemodulepaths`로 `wagtail.core` → `wagtail` 일괄 변환(마이그레이션은 이름만 바뀜 — 리뷰가 8개 모두 확인) |
| 6 | `base`·`blog`·`breads`·`locations` `models.py` | `edit_handlers` → `wagtail.admin.panels`, `*ChooserPanel` · `StreamFieldPanel` → `FieldPanel` |
| 7 | `base/wagtail_hooks.py:1` · `settings/base.py` | `wagtail_modeladmin` |
| 8 | `templates/includes/head.html:30-31` · `bakerydemo/static/wagtailfontawesome/` | 패키지의 Font Awesome 4.7.0 css · 글꼴을 같은 URL로 옮기고 `<link>` 한 줄로 |
| 9 | `search/views.py:6` | `Query`를 `wagtail.contrib.search_promotions.models`에서 |
| 11 | `base/migrations/0007_*` · `blog/migrations/0004_*` (새로) | 폼 필드 4개 변경 · 레거시에 이미 있던 `BlogPageTag.tag` 변경 |
| (check 경고) | `settings/dev.py` | `BASE_URL` → `WAGTAILADMIN_BASE_URL` (같은 값, 관리 화면 알림용) |
| 12 | (없음) | debug-toolbar 9.0.0으로 올려 코드 변경 없이 동작 |

- StreamField: Wagtail 8.1은 `use_json_field`를 무시해 JSON 전환 마이그레이션이 생기지 않는다. DB 칸은 텍스트 그대로이고 SQLite에서 본문 · API가 그대로임을 `PageTextTests` · `ApiTests`가 확인했다. PostgreSQL 등에서는 따로 봐야 한다(추측).

## 기대값 변경 (사람이 정함)
- `bakerydemo/tests/test_keep.py:147`: `bread` 검색 결과에서 `/breads/bagel/` 뺌.
- 근거: Bagel의 제목 · 소개 · 본문에 "bread"가 없다. 원본은 색인에 남은 옛 제목 `'Rye Bread'`(`wagtailsearch_indexentry` id 29, object_id 39 = bagel)가 맞아서 냈다. 8.1 검색은 그 줄을 보지 않는다. 앱 코드로 맞추면 테스트를 속이는 분기가 된다.
- `git diff baseline -- bakerydemo/tests`는 이 한 토막뿐이다.

## 검사 (`.venv312`)
| 완료 기준 | 결과 |
|---|---|
| 1 판 | wagtail 8.1.1 · Django 6.0.11 · Python 3.12.16 |
| 2 기능 | `Ran 20 tests` · `OK` |
| 3 점검 | `System check identified no issues (0 silenced).` |
| 4 마이그레이션 | `No changes detected` |
| 5 ☰ | 사람이 브라우저로 확인함 — 좁은 창에서 ☰로 메뉴가 열리고, 꼬리말 · 빵부스러기 아이콘도 원본과 같다 (서버: 복사본 `bakerydemodb-preview`) |
| 6 테스트 · 기대값 | 위 「기대값 변경」 한 곳 — 사람의 결정, CONTRACT에 예외로 적음 |
| 7 원본 | `.venv` 그대로 |
| 8 실제 DB | 올림: `migrate`(base 0007 · blog 0004 · taggit 0005~6 · wagtailcore 0067~0098 · wagtailsearch 0007~0010 · wagtailsearchpromotions 0003~0008 등 모두 OK) → `update_index`(72개) → 테스트 `Ran 20 tests` · `OK`. 페이지 31 · 이미지 37 · 문서 0 · 문의 1 · 태그 13 (올리기 전과 같음). 백업: `bakerydemodb-legacy` |
| 9 커밋 | 사람이 한다 |

## 리뷰 (`review-diff`, 이 대화를 모르는 서브에이전트)
결론: 코드 쪽 막는 지적 없음. 범위 지킴, 테스트 데이터에 맞춘 분기 없음, `wagtail.core` · `edit_handlers` · `*ChooserPanel` 0건.

| 구분 | 파일:줄 | 지적 | 처리 |
|---|---|---|---|
| 막는 지적 | `test_keep.py:147` · `harness/CONTRACT.md:56` | 완료 기준 6번 「diff 없음」과 기대값 변경이 어긋남 | 사람이 정한 변경. CONTRACT에 예외를 적을지 사람이 정한다 |
| 막는 지적 | 실제 DB | 완료 기준 8번 미달 — `base 0007` · `blog 0004` · `wagtailcore 0067~0098` · `wagtailsearch 0007~0010` 미적용 | 다음 단계(실제 DB 올리기)에서 |
| 참고 | `notes/problems.md:5`, `:22` | 「19개」 · 「bread → 6건」이 낡음 | 고침 |
| 참고 | 완료 기준 5번 | ☰는 리뷰에서 못 봄 | 사람이 확인 중 |
| 참고 | `Dockerfile:1,33` | `production.txt`(올리지 않은 줄)를 깔아 빌드가 깨질 수 있음(추측) | 범위 밖, 운영에 올릴 때 |
| 참고 | `bakerydemo/static/wagtailfontawesome/` | 새 폴더 — 커밋에 꼭 넣어야 함. 아이콘은 브라우저로 비교 필요 | 커밋 때 포함 |
