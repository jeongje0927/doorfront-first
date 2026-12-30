# 문 앞의 1위 — 안정성·가드 점검 결과

- 실행: `python3 tools/test_stability.py` · 2026-12-30 11:05 KST
- 결과: **30 / 30 PASS** — **ALL PASS**

| # | 케이스 | 결과 | 비고 |
|---|---|---|---|
| 1 | 홈서비스 카테고리 24개 (전체 포함) | PASS | 24 |
| 2 | ‘1위가 앱’ 집계 = 카테고리에서 app_first 센 값 | PASS | 10 |
| 3 | 모든 카테고리 상위 10위 · 점수 내림차순 | PASS |  |
| 4 | 대표 8개 분야 · 각 상위 5위 · 점수 내림차순 | PASS |  |
| 5 | 모든 분야 4주 득표 5행 × 6개 서피스 | PASS |  |
| 6 | 활성 질문 46개 · 측정 45 · 빈 응답 1 | PASS | 46/45 |
| 7 | 측정된 질문은 모두 6개 AI 서비스 응답 | PASS |  |
| 8 | 모든 분류 코드가 분류표 6종 안 (보류 1건) | PASS |  |
| 9 | 되묻기 문구 순서: ‘N번 중 M번’(M>N) 0건 · 분야별 ‘n번 중 ask번’ 표시 | PASS | [] |
| 10 | 빈 순위 가드: 홈이 빈 결과 안내 카드 + 출처 링크로 렌더 | PASS |  |
| 11 | 빈 응답 질문 가드: /q/home-repair-quote-platforms 안내 카드 | PASS |  |
| 12 | 스냅샷 없음: 홈 503 + ‘지금은 순위를 열 수 없습니다’ 안내 | PASS |  |
| 13 | 스냅샷 없음: /healthz 503 ok:false | PASS |  |
| 14 | 스냅샷 복원 후 홈 200 | PASS |  |
| 15 | latest_completed_week: 완료·national·ko 중 최신(2027-01-03, v7.5) 선택 | PASS | 2027-01-03 7.5 |
| 16 | 갱신 실패(API 연결 불가): 종료코드 0 · 스냅샷 그대로 | PASS | exit 0 |
| 17 | 갱신 실패: 로그에 실패 사유 기록 | PASS |  |
| 18 | 키 없이 fetch_snapshot 실행: 0 아닌 종료 + 안내 메시지 | PASS |  |
| 19 | archive_current: 이전 스냅샷을 data/history/<주>.json 으로 보관 | PASS |  |
| 20 | 라우트 / → 200 | PASS | 200 |
| 21 | 라우트 /found → 200 | PASS | 200 |
| 22 | 라우트 /design → 200 | PASS | 200 |
| 23 | 라우트 /how → 200 | PASS | 200 |
| 24 | 라우트 /checklist → 200 | PASS | 200 |
| 25 | 라우트 /ics/75.19.ics → 404 | PASS | 404 |
| 26 | 라우트 /field/unknown → 404 | PASS | 404 |
| 27 | 라우트 /category/unknown → 404 | PASS | 404 |
| 28 | 라우트 /q/unknown → 404 | PASS | 404 |
| 29 | ICS 응답 Content-Type text/calendar | PASS |  |
| 30 | Vercel api/index.py: __page rewrite 12종 → 200/404 정상 | PASS |  |
