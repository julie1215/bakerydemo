# 풀 문제 — 초안 (고를 사람: 나)

출처: `notes/gap.md`. 올린 기준: 올리기를 막는 줄, 또는 `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄.
공통 확인 명령(이하 「테스트」):
`python manage.py test bakerydemo.tests --settings=bakerydemo.settings.test --keepdb` → 20개 모두 OK (`baseline`에서 `PageTextTests` 추가)

## 얽힌 묶음
- **묶음 A (판 사슬)**: 1 · 2 · 3 — Python · Django · Wagtail · Pillow는 따로 못 올린다. 한 번에.
- **묶음 B (import 경로)**: 4 · 5 · 6 · 7 — 묶음 A를 올리는 순간 함께 터진다. 함께 고친다.
- **묶음 C (데이터)**: 9 · 10 · 11 — 마이그레이션 한 번에 같이 드러난다.

| # | 문제 | 근거 | 완료 상태 | 확인 방법 |
|---|---|---|---|---|
| 1 | Python 3.10에 묶여 Django 6(3.12 필요)을 못 깐다 | gap P1 · `runtime.txt:1`, `Dockerfile:1`, `:33` | 새 `.venv`가 Python 3.12, `runtime.txt`·`Dockerfile`도 3.12 | `.venv\Scripts\python.exe --version` |
| 2 | Django<4.1 · wagtail<2.17 핀과 Pillow<10 사슬 | gap P2 · P3 · `requirements/base.txt:1`, `:3`, wagtail 2.16 METADATA:34 | `pip list`에 Django 6.0.x · wagtail 8.1.x · Pillow(8.1이 받는 판) | `.venv\Scripts\python.exe -m pip list` (또는 `py -3.12 ..\setup\kituv.py pip list -p .venv`) |
| 3 | django-taggit · modelcluster · DRF가 8.1 범위 밖 | gap 「목표가 요구하는 범위」 | taggit 5–6.x, modelcluster 6.5+, DRF 3.18+ | 위 `pip list` |
| 4 | `wagtail.core` import · 앱 등록 | gap C1 · C2 · `settings/base.py:60` 외 | `wagtail.core`가 코드에 0건, 서버가 뜬다 | `rg "wagtail\.core" bakerydemo` 결과 없음 + `manage.py check` |
| 5 | 옛 마이그레이션의 `wagtail.core` import | gap C3 | `manage.py migrate`가 import 오류 없이 돈다 | `manage.py showmigrations` |
| 6 | 편집 패널 클래스 삭제 | gap C4 | `edit_handlers` · `*ChooserPanel` · `StreamFieldPanel` 0건 | `rg "edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel" bakerydemo` |
| 7 | modeladmin 분리 — 앱 로딩 실패로 모든 화면이 죽는다 | gap C6 · `base/wagtail_hooks.py:1`, `settings/base.py:57` | 서버가 뜬다 (대체 패키지 또는 snippets로 이전) | `manage.py check` + 테스트 |
| 8 | wagtailfontawesome — 모든 화면 head가 이 태그를 쓴다 | gap P4 · T1 · `templates/includes/head.html:30-31`. 유저 화면 아이콘: `templates/includes/footer.html:9-27` (GitHub · Twitter · 링크), `templates/tags/breadcrumbs.html:11` (홈) | 패키지 제거 또는 대체, 모든 화면 200, 꼬리말 · 빵부스러기 아이콘이 원본과 같다 | 테스트(메뉴) + 브라우저로 꼬리말 아이콘 3개 · 빵부스러기 홈 아이콘 비교 |
| 9 | 검색: `Query` 이동 + 인덱스 교체 | gap C5 · D2 · `search/views.py:6`, `:38`, `:41` | bread → 5건 (Bagel은 낡은 색인 탓이라 사람이 기대값에서 뺌, `notes/keep.md` 검색 절), yeast → 1, reykjavik → 1, zzzz → 없음 | 테스트(SearchTests) + `/search/?q=bread` |
| 10 | StreamField 텍스트 → JSON 변환 | gap D1 | 본문이 원본과 같고 API 응답 72개가 같다 | 테스트(ApiTests · BlogTests) + 글 하나를 브라우저로 원본과 비교 |
| 11 | 2.16 → 8.1 한 번에 migrate가 막힐 수 있다 (+ 레거시 blog 미반영 변경) | gap D3 · C9 | `migrate` 성공, 페이지 31 · 이미지 37 | 테스트(DataTests) + `manage.py showmigrations` · `makemigrations --check` |
| 12 | debug-toolbar <4 핀 · 무조건 import | gap P5 · `urls.py:5`, `:24` | 9.x로 올리거나 DEBUG일 때만 로드, 서버가 뜬다 | `manage.py check` |
| 13 | ☰ 접기가 jQuery 1.12.4 · bootstrap.js 3.3.7에 기댄다 | gap F1 · `templates/base.html:42-43` | 올린 뒤에도 좁은 창에서 ☰로 메뉴가 열린다 | 브라우저(좁은 창에서 ☰ 클릭) — 테스트로는 못 잡음 |

## 올리지 않은 줄
| gap 줄 | 이유 |
|---|---|
| P6 · C7 운영 의존성 · 운영 설정 | 운영 배포만 막는다. 로컬 목표(8.1 · 6 · 3.12로 돈다)와 keep.md 기능에는 영향 없음 — 운영에 올릴 때 따로 |
| C8 `USE_L10N` | Django가 무시한다. 무해 |
| T2 블록 아이콘 | 관리 화면용. 범위 밖(/admin/) |
| F2 html5shiv · respond | IE8용 죽은 코드. 기능에 영향 없음 |
| D4 DB 기준점 · S1 테스트 0개 | 이미 해결(`bakerydemodb-legacy`, 커밋 `4740577`) |
| 매장 화·목 버그 | 레거시 동작 그대로 지킨다(테스트가 고정). 고치는 건 업그레이드 범위 밖 |
