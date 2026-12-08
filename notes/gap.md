# 차이 분석 — 지금 판 → Wagtail 8.1 · Django 6 · Python 3.12

작성 2026-12-08. 고치지도 설치하지도 않고 읽기만 했다.
근거 표기: `파일:줄` = 저장소 코드, 「휠」 = PyPI에서 받은 wagtail-8.1.1 휠을 풀어 본 것(설치·실행 안 함),
「PyPI」 = PyPI 메타데이터, 「문서」 = docs.wagtail.org Upgrading Wagtail 지원 표 · Django FAQ.
직접 확인하지 못한 것은 **추측**이라고 적었다.

## 지금 판 (`.venv`, importlib.metadata로 확인)
Python 3.10.22 · Django 4.0.10 · wagtail 2.16.3 · django-taggit 2.1.0 · django-modelcluster 5.3 · Pillow 9.5.0 ·
Willow 1.4.1 · djangorestframework 3.15.1 · draftjs-exporter 2.1.7 · wagtailfontawesome 1.1.4 · django-debug-toolbar 3.8.1 · django-dotenv 1.4.1

## 목표가 요구하는 범위
| 패키지 | 요구 범위 | 근거 |
|---|---|---|
| Wagtail 8.1 | Django 5.2 · 6.0 · 6.1, Python 3.11–3.15 | 문서 |
| Django 6.0 | Python 3.12 · 3.13 · 3.14 | 문서 (Django FAQ) |
| wagtail 8.1.1 | Django>=5.2, django-taggit>=5.0,<7, django-modelcluster>=6.5,<7, djangorestframework>=3.18,<4, Pillow>=9.1.0, Willow[heif]>=1.11,<2, draftjs_exporter>=7.3,<8, modelsearch>=1.3.2,<1.4, django-tasks>=0.9,<0.13 | PyPI |
| wagtail-modeladmin 2.5.0 | Wagtail>=7.0, Python>=3.10 | PyPI |
| django-debug-toolbar 9.0.0 | Django>=5.2, Python>=3.10 | PyPI |
| wagtailfontawesome 1.2.1 (마지막, 2020-01) | Django>=1.7.1, wagtail>=1.4.0 (위 범위 없음) | PyPI |

## 차이 표
| # | 구분 | 무엇 | 영향 | 근거 |
|---|---|---|---|---|
| P1 | 패키지 | Python 판 고정 3.9/3.10 | 막음 | `runtime.txt:1` (3.10.2), `Dockerfile:1` (python:3.9-slim), `Dockerfile:33` (python3.9 venv) |
| P2 | 패키지 | Django<4.1, wagtail<2.17 핀 | 막음 | `requirements/base.txt:1`, `requirements/base.txt:3` |
| P3 | 패키지 | Pillow: wagtail 2.16이 <10으로 묶음. 9.5.0의 cp312 휠은 Windows용(win32, win_amd64)만 있음 → Linux(Docker)에서 3.12 설치 불가 | 막음 (wagtail을 함께 올려야 풀림) | venv `wagtail-2.16.3.dist-info/METADATA:34`, PyPI 파일 목록 |
| P4 | 패키지 | wagtailfontawesome: 설치판 1.1.4가 `wagtail.core.hooks`와 `pkg_resources`를 import. 마지막 판 1.2.1(2020)이 8.1에서 도는지는 **추측**(안 돌 가능성 높음) | 막음 | venv `wagtailfontawesome/wagtail_hooks.py:2`, `:11`, `requirements/base.txt:4`, `settings/base.py:65` |
| P5 | 패키지 | django-debug-toolbar <4 핀, URL에서 무조건 import | 막음 | `requirements/base.txt:5`, `urls.py:5`, `urls.py:24`, `settings/base.py:66`, `settings/base.py:78` |
| P6 | 패키지 | 운영 의존성 옛 판: elasticsearch==5.5.3, dj-database-url==0.4.1, whitenoise<5.1, django-storages<1.9 등 | 운영만 막음 | `requirements/production.txt` |
| C1 | 코드 | `wagtail.core` 없음 (→ `wagtail`, `wagtail.models`, `wagtail.fields`, `wagtail.blocks`) | 막음 | 휠에 `wagtail/core` 없음. `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`, `:11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `base/blocks.py:3`, `urls.py:9` |
| C2 | 코드 | 앱 등록 `'wagtail.core'` | 막음 | `settings/base.py:60` |
| C3 | 코드 | 옛 마이그레이션이 `wagtail.core.blocks/fields`를 import | 막음 | `base/migrations/0001_initial.py:8-9`, `blog/migrations/0001_initial.py:10-11`, `breads/migrations/0001_initial.py:8-9`, `locations/migrations/0001_initial.py:9-10`, 각 앱 `0002`·`0003`도 같음 |
| C4 | 코드 | `wagtail.admin.edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel` 없음 | 막음 | 휠 `admin/panels/`에 FieldPanel · MultiFieldPanel · InlinePanel · PageChooserPanel만. `base/models.py:8-14`, `:19`, `blog/models.py:13`, `:16`, `:18`, `breads/models.py:7-9`, `:14`, `locations/models.py:10`, `:13` |
| C5 | 코드 | `wagtail.search.models.Query` 없음 → `wagtail.contrib.search_promotions.models.Query` | 막음 · 검색 깨짐 | 휠 `contrib/search_promotions/models.py:12`, `:21`. `search/views.py:6`, `:38`, `:41` |
| C6 | 코드 | `wagtail.contrib.modeladmin` 없음 (wagtail-modeladmin 패키지로 분리) | 막음 (앱 로딩 실패 → 모든 화면) | 휠 `contrib/`에 없음. `base/wagtail_hooks.py:1`, `settings/base.py:57` |
| C7 | 코드 | 운영 설정: `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`(Django 5.1에서 삭제, `STORAGES`로), elasticsearch5 백엔드(휠에는 es7/8/9 · opensearch2/3만) | 운영만 막음 | `settings/production.py:92`, `:101`, `:110`, `:54` |
| C8 | 코드 | `USE_L10N` 설정(Django 5.0에서 삭제, 무시됨) | 무해 | `settings/base.py:152` |
| C9 | 코드 | `blog` 앱에 마이그레이션에 안 들어간 모델 변경이 이미 있다(레거시) | 올릴 때 makemigrations에 섞임 | 테스트 실행 출력 "Your models in app(s): 'blog' have changes that are not yet reflected in a migration" |
| T1 | 템플릿 | 모든 화면 head가 `{% load wagtailfontawesome %}` · `{% fontawesome_css %}` 사용 (P4와 묶임) | 막음 (태그 라이브러리 없으면 모든 화면 오류) | `templates/includes/head.html:30-31` |
| T2 | 템플릿 | 블록 아이콘 `fa-paragraph` · `fa-s15` (관리 화면용) | 유저 화면 영향 없음 | `base/blocks.py:59`, `:66` |
| F1 | 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7에 ☰ 접기가 기댐. 지원 끝남 | 깨질 위험 (판을 바꾸면 ☰) | `templates/base.html:42-43`, `templates/includes/header.html` (`data-toggle="collapse" data-target="#main-navigation"`) |
| F2 | 프런트 | IE8용 html5shiv · respond | 무해(죽은 코드) | `templates/includes/head.html:46-47` |
| D1 | 데이터 | StreamField 기본값이 JSON 저장으로 바뀜 (`use_json_field=True`). 모델은 인자 없음, DB 본문은 텍스트 | 깨질 위험 (본문 · API · 데이터) — 변환 성공 여부 **추측** | 휠 `fields.py:111`. `base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` |
| D2 | 데이터 | 검색이 modelsearch로 분리(새 인덱스 테이블). 인덱스를 다시 만들어야 한다 | 검색 결과가 바뀔 위험 | 휠 `search/index.py` (`from modelsearch.index import *`), `search/models.py`. `settings/base.py:181`, `load_initial_data.py:42` |
| D3 | 데이터 | 2.16 → 8.1을 한 번에 migrate. 공식 문서는 「기능 릴리스를 하나씩」 올리길 권한다(한 번에 많으면 makemigrations가 실패하기 쉽다) | 막힐 위험 — 막히면 판을 나눠 올린다(교안 8쪽) | 문서. DB는 wagtailcore `0066`까지 적용(`showmigrations`) |
| D4 | 데이터 | DB 파일이 git 밖에 있다 | 되돌릴 곳 없음 → 해결됨: `bakerydemodb-legacy` 복사 | `.gitignore:15`, `settings/base.py:116-121` |
| S1 | 안전망 | 테스트 0개 → 해결됨: `bakerydemo/tests/test_keep.py` 19개(커밋 `4740577`) | — | 저장소 검색 |

## keep.md 기능별 위험
| 기능 | 위험 | 관련 줄 |
|---|---|---|
| 메뉴 · ☰ | 앱 로딩이 막히면(C1 · C6 · P4 · T1) 모든 화면이 안 뜬다. ☰는 jQuery/bootstrap.js를 바꾸면 깨질 수 있다 | F1, T1 |
| 블로그 순서 · 태그 | taggit 2.1→6.x, modelcluster 5.3→6.5로 크게 이동. 태그 경로 `@route`는 8.1에도 있음. 동작은 **추측** | `blog/models.py:74`, `:173`, `:181-183`, `:206` |
| 빵 원산지 · 종류 | 본문 외 필드는 ForeignKey라 위험 낮음. 본문은 D1 | `breads/models.py:104`, `:116`, D1 |
| 매장 영업시간 · 상태 | Wagtail과 무관(`datetime.now`). 화·목 버그도 그대로 남음 | `locations/models.py:185-186` |
| 검색 | Query 이동(C5) + 인덱스 교체(D2) | C5, D2 |
| 문의 | `AbstractEmailForm` 경로는 8.1에도 같다. 저장 · 감사 화면 동작은 **추측** | `base/models.py:18`, `:342` |
| 외부 연동 API | API 코드가 크게 바뀌었다(휠 `api/v2/views.py:78`, `:499`). 응답 항목이 같을지는 **추측** → 스냅숏 72개로 확인 | `api.py:13-15`, D1 |
| 데이터 | D1 · D3 | D1, D3 |
