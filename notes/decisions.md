# 판단 기록 — 내가 정한 것과 까닭

한 줄에 판단 하나. 날짜는 모두 2026-12-08.

| # | 판단 | 까닭 | 근거 |
|---|---|---|---|
| 1 | 판을 나누지 않고 2.16 → 8.1을 한 번에 올렸다 | 교안 8쪽 방향. 공식 문서는 판을 하나씩 권하지만, 막히면 기준점(`baseline`)으로 돌아가 나누기로 했다. 결과: `migrate`가 한 번에 성공해 나눌 필요가 없었다 | `notes/gap.md` D3, `notes/review-upgrade.md` |
| 2 | bread 검색 기대값에서 Bagel을 뺐다 | Bagel 글자에 "bread"가 없고, 원본은 색인에 남은 옛 제목 `'Rye Bread'`가 맞아서 냈다. 앱 코드로 맞추면 테스트를 속이는 분기가 된다 | `notes/keep.md` 검색 절, `harness/CONTRACT.md` 완료 기준 6번 예외 |
| 3 | 매장 화 · 목 영업 상태 버그는 고치지 않았다 | 레거시 동작을 그대로 지키는 것이 이번 범위다. 고칠지는 따로 정한다 | `LocationTests.test_open_status_message`, `CLAUDE.md` 공통 규칙 |
| 4 | 운영 설정 · 운영 의존성(`settings/production.py` · `requirements/production.txt`)은 올리지 않았다 | 로컬 목표와 지킬 기능에 영향이 없다. 운영에 올릴 때 따로 한다. 그래서 Docker 빌드는 확인하지 않았다 | `notes/problems.md` 「올리지 않은 줄」 |
| 5 | wagtailfontawesome 패키지를 빼고 Font Awesome 4.7.0 파일을 같은 URL로 옮겼다 | 패키지가 2020년 이후 갱신이 없고 8.1에서 import가 깨진다. 같은 URL이면 화면 HTML이 원본과 같다 | `templates/includes/head.html`, `bakerydemo/static/wagtailfontawesome/` |
| 6 | modeladmin은 snippets로 옮기지 않고 wagtail-modeladmin 패키지를 썼다 | 관리 화면은 범위 밖이다. import 한 줄로 끝나는 가장 작은 변경이다 | `base/wagtail_hooks.py:1` |
| 7 | jQuery 1.12.4 · bootstrap.js 3.3.7은 그대로 두었다 | ☰가 여기에 기대고, 바꾸면 화면이 깨질 위험만 생긴다. 올린 뒤 ☰를 브라우저로 확인했다 | `notes/problems.md` 13번 |
| 8 | 지원 중단 경고는 남은 것이 없어 고칠 것이 없다. `ResourceWarning`(Wagtail 그림 썸네일의 임시 파일)은 라이브러리 안이라 두었다 | 우리 코드가 아니다 | `-Wa` 테스트 출력, `wagtail/images/models.py:602` |
| 9 | StreamField의 JSON 전환 마이그레이션은 만들지 않았다 | 8.1이 `use_json_field`를 무시해 Django가 변경을 찾지 않는다. SQLite에서 본문 · API가 그대로임을 테스트로 봤다. PostgreSQL에서는 따로 봐야 한다(추측) | `PageTextTests` · `ApiTests`, `notes/review-upgrade.md` |
| 10 | 실제 DB를 올린 뒤 검색 색인을 다시 만들었다 | 새 검색(modelsearch)은 색인을 새로 채워야 한다. 백업은 `bakerydemodb-legacy` | `update_index` 출력 72개 |
| 11 | GitHub 공개 저장소에 push했고, 기본 브랜치를 `modernize`로 바꿨다 | 보안 점검에서 새 비밀이 없었다. 데모 지도 키는 2022 원본 그대로다. 커밋 작성자 이메일이 공개되는 것은 받아들였다 | 보안 점검 보고(대화), `git ls-remote origin` |
