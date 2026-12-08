# 유지할 기능 — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

기준: 레거시(64a1021)를 `127.0.0.1:8040`에서 HTTP로 확인한 결과. `[x]` 확인됨, `[ ]` 못 봄.
요청서(`request.md`)의 8개 항목을 뼈대로, 확인된 값을 붙였다.

## 메뉴
- [x] 상단 메뉴 6개 순서: Breads `/breads/` → Locations `/locations/` → Blog `/blog/` → Gallery `/gallery/` → Contact Us `/contact-us/` → About `/about/`
- [x] 로고(홈 `/`)와 위 메뉴 링크의 페이지가 모두 200
- [x] 헤더에 검색 입력창이 있음
- [x] ☰ 단추 HTML이 있음 (`navbar-toggle` + `collapse navbar-collapse`)
- [x] 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열림

## 블로그
- [x] `/blog/` 목록은 발행일 내림차순: Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → Joy of (Baking) Soda → Greatest Thing Since Sliced Bread → Tracking Wild Yeast
- [x] 태그 링크 8개: baking, dessert, fermentation, fire, grain, sandwich, soda, yeast
- [x] `/blog/tags/yeast/` → 3편(Wild Yeast, Bread and Circuses, Joy of Soda)만
- [x] `/blog/tags/soda/` → 1편(Joy of Soda)만
- [x] 없는 태그(`/blog/tags/nope/`)는 302로 `/blog/`에 돌아감
- [x] 글 상세 `/blog/wild-yeast/` 200

## 빵
- [x] `/breads/` 목록 카드에 Origin과 Type이 보임 (카드 11개)
- [x] 상세 `/breads/anadama-bread/` → Origin "United States (New England)", Type "Yeast bread"

## 매장
- [x] `/locations/` 목록과 상세 6곳 모두 200
- [x] 상세에 요일별 영업시간. 예: Reykjavik MON 9am–6pm … SUN Closed
- [x] 영업 상태 문구: "currently open" / "Sorry, this location is currently closed"
- [x] "open" 문구: 시계를 가정해 확인. Reykjavik 월 12:00 → "currently open", 월 20:00 · 일 12:00 → closed. (실제 시계·브라우저로 본 건 아님)
- [x] 화요일 12:00은 영업시간(9am–8pm) 안인데도 closed (아래 주의의 버그)

## 검색
- [x] `bread` → 빵 1개(Black bread) + 글 4편
  - 2026-12-08 변경: 원본은 Bagel도 냈지만, Bagel 글자에는 "bread"가 없고 색인에 남은 옛 제목("Rye Bread", `wagtailsearch_indexentry` id 29)이 맞은 것이었다. Wagtail 8.1 검색은 그 줄을 보지 않는다. 사람이 정해 기대값에서 뺐다(`test_keep.py:147`).
- [x] `yeast` → 글 1편(Tracking Wild Yeast)
- [x] `reykjavik` → 매장 1곳
- [x] 결과 없음 → "No results found"

## 문의
- [x] `/contact-us/` 폼 필드: subject, your_name, your_email, purpose(Comment/Question/Feedback), body
- [x] 보내면 같은 주소에서 감사 화면 ("Thanks! We've received your message and will get back to you shortly.")

## 외부 연동 API
- [x] `/api/v2/pages/` total_count 30, `limit` 최대 20 (초과 시 400 "limit cannot be higher than 20")
- [x] 목록 항목: `id`, `meta{type, detail_url, html_url, …}`, `title`
- [x] 상세 `/api/v2/pages/62/` meta 키: type, detail_url, html_url, slug, show_in_menus, seo_title, search_description, first_published_at, alias_of, parent, locale
- [x] `origin`, `bread_type` 같은 모델 필드는 API에 안 나옴 (`unknown fields`). 그대로 유지
- [x] `/api/v2/images/` total 37, 항목에 `download_url`, `tags`
- [x] `/api/v2/documents/` total 0
- [x] `html_url`, `detail_url`은 `http://127.0.0.1:8000/…` (Site 레코드 값). 그대로여야 함

## 데이터
- [x] 페이지 30개, 이미지 37개, 문서 0개, 문의 접수 1건 (id 1)

## 주의
- 영업 상태 버그: 코드는 `TUE`, `THU`와 비교하는데 DB 요일 값은 `TUES`, `THUR`이라서 화·목에는 영업시간 중에도 항상 "closed". 올린 뒤에도 같게 둘지, 고칠지 정해야 함.
- 확인 중 문의 폼 시험 제출 1건(id 2)이 DB에 들어갔고 바로 지움. 지금은 원래 1건만 있음.
- 매장 상세 지도(2026-12-08): 원본에 박힌 2022 데모 키를 Google이 거부해(`403 The provided API key is invalid`) 원본부터 지도 자리가 비어 있었음. 사람이 고치기로 함 → 키를 환경 변수 `GOOGLE_MAP_API_KEY`(또는 `.env`)에서 읽고, 키가 없으면 지도 칸과 Google 스크립트를 내지 않음. 보이는 글자 · API는 그대로.
