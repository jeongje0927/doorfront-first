# 문 앞의 1위 — doorfront-first

> **밤 10시 반, 싱크대 밑에서 물이 샌다. 밸브를 잠그면 — AI가 1위로 부른 곳의 정체가 열린다.**

GenRank.com 개발 트랙 리부트 신작 **「문 앞의 1위」** MVP. GenRank.com API v2(한국 전국 지수, 측정 주 **2026-12-27**, 방법론 **v7.3**)의 실제 순위·4주 득표·AI 6개 서비스 응답 원문을 주 1회 스냅샷으로 받아 **서버 렌더(SSR)** 로 보여 줍니다.

**이 서비스 아니면 모를 사실**

- 홈서비스 **24곳 중 10곳(41.7%)** 의 1위가 기사님이 아니라 **앱·플랫폼** — 숨고 7곳(홈 서비스 전체·배관·전기·냉난방·입주 시공·열쇠·집수리), 미소(청소), 오늘의집(인테리어), 빼기 앱(폐기물).
- **에어컨(냉난방) 설치 1~5위**는 숨고 · LG전자 · 삼성 · 미소 · 경동나비엔 — **동네 설치 기사가 한 곳도 없습니다.** 청소는 상위 5곳이 **전부 앱**입니다.
- 전국으로 배관 질문 8개를 물으면 **GPT-6 Luna는 8번 중 8번**, **네이버 AI탭은 7번** 업체 이름을 하나도 부르지 않고 **“어느 지역이세요?”** 라고 되묻습니다. 8개 분야 45개 응답 전체로는 GPT **27/45**, 네이버 AI탭 **28/45**.
- **2027-01-03 방법론 7.5** “사는 곳·플랫폼은 답이 아니다” — 12-27 답변의 ‘사는 곳’ 이름 124개 중 90개가 셈에 들어갔습니다. 1위가 앱인 10곳이 다음 주에 바뀔 수 있어, **01-03 재판 알림 `.ics`** 와 D-day 카운트다운을 둡니다.

---

## 첫 화면 — 밸브를 돌리면 결과가 열린다 (390×844 실측)

| 잠김 밸브 (첫 화면) | 돌리는 중 | 돌린 뒤 — 결과가 열린다 | 분야 전환 — 에어컨 |
|---|---|---|---|
| ![잠김](docs/images/home-390-locked.png) | ![회전](docs/images/home-390-turning.png) | ![열림](docs/images/home-390-open.png) | ![에어컨](docs/images/field-hvac-390.png) |

- **제로 입력**: 열자마자 어두운 싱크대 아래, 물이 떨어지는 밸브 손잡이 하나. 입력란·선택·설명 없음.
- **드래그 270°**: 손가락을 밸브 중심 둘레로 왼쪽(반시계)으로 돌리면 −270°까지 쌓이고 100%에서 잠깁니다. **1탭 폴백**(「한 번 눌러 잠그기」 50px 버튼) · **키보드 `←`**(18°×15) · **건너뛰기 링크**.
- **소리**: WebAudio로 합성한 물방울(정현파 1,150→560Hz) · 잠길 때 낮아지는 정지음. 첫 손짓 뒤에만 울리고 끄기 버튼 있음.
- **밝아짐**: 물이 멈추면 제목이 “물이 멈췄다.”로 바뀌고 0.9초 동안 부엌 전등 색으로 밝아진 뒤 결과로 내려갑니다.
- **JS 없이도** 결과 HTML은 그대로 문서에 있습니다(숨김 없음). 스크립트가 없으면 첫 화면 아래로 결과를 바로 읽습니다.

| 되묻기 증거 카드 | /found | /design | 1440 데스크톱 |
|---|---|---|---|
| ![발견 카드](docs/images/home-390-ask.png) | ![found](docs/images/found-390.png) | ![design](docs/images/design-390.png) | ![1440](docs/images/home-1440-locked.png) |

- **분야 칩 8개**(배관·누수 / 에어컨·냉난방 / 전기 / 열쇠·도어락 / 청소 / 집수리 / 입주 시공·점검 / 폐기물 수거): 실제 `<a href="/field/…">` 라 JS가 없으면 페이지를 열고, JS가 있으면 서버 렌더와 같은 마크업을 즉시 다시 그려 끼웁니다(`history.pushState`, title·canonical·og 갱신).
- **바로 할 일 3개**: [현장 업체 원문 보기](GenRank `/ko-kr/e/…`) · [01-03 7.5 재판 알림 `.ics` 받기](/ics/75.ics) · [배관·에어컨 체크리스트 저장](/checklist).
- **재방문**: 저장한 분야·주·1위를 `localStorage` 에 두고, 다음 방문 때 “저장한 분야 — 1위 ○○(앱) 유지 / 지난번과 바뀜!” 노트를 띄웁니다.

---

## 실행

```bash
cd work_genrank_valve
pip install -r requirements.txt
python3 app.py                      # http://127.0.0.1:8000  (화면은 data/snapshot.json 만 읽음 — API 키 불필요)
```

```bash
# 검사 4종 (모두 로컬 스냅샷 · Playwright Chromium)
python3 tools/source_check.py        # SSR 자료 옆 출처·원문 링크 93케이스
python3 tools/link_check.py          # 83페이지·내부 49·GenRank 260 링크·OG 83
python3 tools/test_stability.py      # 빈 결과·스냅샷 없음·API 오류·새 주 판별·Vercel 엔트리 29케이스
LD_LIBRARY_PATH=/workspace/.local/chrome-libs/usr/lib/x86_64-linux-gnu \
  python3 tools/phone_audit.py       # 폭 7종 × 10페이지 70회 로드 · 인터랙션
LD_LIBRARY_PATH=/workspace/.local/chrome-libs/usr/lib/x86_64-linux-gnu \
  python3 tools/capture_images.py    # docs/images + downloads/…/doorfront_v1_*.png
```

---

## 검증 결과 (요약)

| 검사 | 결과 |
|---|---|
| `tools/source_check.py` | **93 / 93 PASS — ALL PASS** (`docs/source-check.md`) |
| `tools/phone_audit.py` | 폭 7종(320~1440) × 10페이지 **70회 로드 · 가로 넘침 0 · 콘솔 오류 0** · 390×844 첫 화면 최대 끝 **701px ≤ 844** · 누름 칸 최소 **44px** · 최소 글자 **11px** · 드래그/1탭/키보드/칩/체크리스트/JS 끔 **전부 PASS** (`docs/phone-check.md`) |
| `tools/link_check.py` | 사이트맵 **83페이지 전부 200** · 내부 링크 49개 위반 0 · GenRank.com 절대 링크 **260개(고유)** 형식 위반 0 · OG 83장 누락 0 (`docs/link-check.md`) |
| `tools/test_stability.py` | **29 / 29 PASS** — 빈 순위 가드 · 빈 응답 질문 · 스냅샷 없음 503 안내 · API 오류 시 이전 스냅샷 유지 · 새 측정 주 판별 (`docs/stability-check.md`) |
| 키·비밀값 | 소스·문서·데이터에 `grk_` 토큰·키 값 **0건** (source_check 케이스 8이 검사) |
| SSR GenRank 링크 | 모든 페이지 SSR HTML의 `<a href="https://www.genrank.com/…">` — `display:none`·`hidden` 없음 (검사 케이스) |

스크린샷(390×844 · 2x / 1440×900): `downloads/contests/genrank/doorfront_v1_*.png` 8장 —
`390_locked` · `390_open` · `390_chip_hvac` · `390_found` · `390_design` · `1440_locked` · `1440_open` · `1440_found`.

---

## 데이터 — 무엇을 API에서 그대로 가져왔나

측정 주 **2026-12-27**(에디션 2026년 12월 27일 주) · 방법론 **v7.3** · 한국 전국 지수. 첫 수집 **45회 호출**(질문 46개 결과 차감 포함, 분당 30 한도 지키려 2.2초 간격) — 수집 직후 잔여 한도 724회.

| 엔드포인트 | 쓰임 | 호출 |
|---|---|---|
| `GET /runs?language=ko` | 최신 **완료** national·ko 측정 주 판별 | 1 |
| `GET /methodology?language=ko` | 현재 7.3 · 다음 7.5(2027-01-03) · 8.0(2027-01-10) 변경 기록 | 1 |
| `GET /models?language=ko` | 서피스 가중치(참고) | 1 |
| `GET /categories?language=ko` | 홈 서비스 서브트리 — 리더 있는 **24개 카테고리** | 1 |
| `GET /categories/{key}/rankings?limit=10` | 24개 카테고리 순위·점수·**previous_rank(전주 순위)** | 24 |
| `GET /categories/{key}/matrix?limit=5` | 대표 8개 분야 4주 득표(서비스별 mentions/trials) | 8 |
| `GET /categories/{key}/questions` | 8개 분야 질문 목록 → **`status: active`만 사용** | 8 |
| `GET /questions/results?slugs=…` | 활성 46개 질문의 응답 원문·이름 목록 (`entities`) | 1 (질문당 1건 차감) |

원자료는 `data/raw/2026-12-27/` 에 그대로 보관합니다. `tools/build_snapshot.py` 가 `data/snapshot.json`(화면용, 243KB)을 만듭니다.

- **활성 질문만**: `/categories/{key}/questions` 는 은퇴(retired) 질문도 주므로 `status: active` 로 걸렀습니다(46개). 은퇴 질문 응답에는 옛 패널(claude-sonnet-5 등)이 섞입니다.
- **빈 응답 1건**: 집수리 `home-repair-quote-platforms` 는 이번 주 응답이 비어 있습니다 → `/q/` 에서 “이번 주는 응답이 비어 있습니다” 카드로 보여 줍니다.
- **4주 득표와 점수는 다릅니다**: 청소 1위 미소는 점수 301.9, 4주 득표 94/192편(49.0%). 표에는 득표를, 순위에는 GenRank 점수를 씁니다.

### 되묻기(지역 질문) 판정 규칙

응답의 `entities` 가 **0개**이고 본문이 `어느 지역 / 지역을 알려 / 어느 동네 / 시·구 / 어느 시 …` 를 포함하면 **지역 되묻기**로 셉니다. 사람이 문장을 고르지 않고 규칙으로 셌고, 근거로 응답 원문 인용 + 질문 원문 링크를 함께 보여 줍니다.

- 배관: GPT-6 Luna **8/8**, 네이버 AI탭 **7/8**, Claude Haiku 5.5 1/8, Gemini·구글 AI 개요·네이버 AI 브리핑 0/8
- 8개 분야 합계(45응답/서피스): 네이버 AI탭 **28**, GPT-6 Luna **27**, Claude 1, Gemini·구글 AI 개요·네이버 AI 브리핑 0

---

## 분류 — ‘앱·제조사·현장 업체’ 는 사람이 판정한 표

GenRank API에는 “앱인지 현장 업체인지” 라벨이 없습니다. 2026-12-27 주 상위 5위 **고유 90개**를 이름·공개 홈페이지 소개 기준으로 하나씩 판정해 `valve_classify.py` 와 `docs/classify.md` 에 **근거·확신도와 함께 그대로 공개**했습니다.

| 코드 | 라벨 | 기준 |
|---|---|---|
| `app` | 앱·플랫폼 | 주문·예약·견적·중개를 앱/웹으로 하는 플랫폼 |
| `maker` | 제조사 | 제품을 만들어 파는 브랜드·제조사(본사) |
| `local` | 현장 업체 | 사람이 현장에 나가 시공·수리·점검하는 업체 |
| `national` | 전국 기업 | 본사·가맹망으로 운영하는 서비스 기업(방역·보안·세탁·서비스센터·가스) |
| `public` | 공공기관 | 한국전력공사·한국에너지공단·한국지역난방공사 |
| `hold` | 분류 보류 | 애매해 억지로 넣지 않은 이름 (명정보기술 1건) |

**1위가 앱** 은 `app` 코드만 셉니다 → **10/24 (41.7%)**. 상위 3위 안에 앱이 하나라도 있는 곳 **17/24**, 상위 5위 안 **18/24**. 1위 유형 분포: 앱 10 · 현장 업체 6 · 제조사 3 · 전국 기업 5.
공개 홈페이지로 확인한 4곳: 클린벨(cleanbell.co.kr — 입주청소 견적 매칭 앱) · 여기로(yeogiro24.co.kr — 대형폐기물 간편배출 앱) · 홈체크(homecheck.kr — 아파트 사전점검 전문 기업) · 도어락119(doorlock119.com — 서울·경기·인천 방문 설치 업체).

한계: 사람 1인의 판정이라 공식 분류가 아니고, 한 회사가 여러 얼굴을 가진 경우(한샘=제조+유통) 한 라벨만 골랐으며, ‘전국 기업’과 ‘현장 업체’의 경계에는 해석 여지가 있습니다. 이 문장은 `/how`·`/found`·푸터에도 그대로 적었습니다.

---

## SEO · 신뢰성 규칙 (v14.1 계승)

- **83개 SSR 페이지**: `/` · `/field/{id}` 8 · `/category/{key}` 24(홈서비스 24곳) · `/q/{slug}` 46 · `/found` `/how` `/design` `/checklist`. 전부 `<title>`·meta description·canonical·**고유 OG 이미지(1200×630, `public/og/*.png` 83장)**.
- `sitemap.xml`(83 URL) · `robots.txt` · `/healthz` · 404·503 안내 페이지.
- **외부 CDN·웹폰트·외부 이미지 0개** — CSS 26KB · JS 22KB 자체 호스팅.
- **자료 옆 출처**: 모든 수치 블록 아래 `.src-line` — “출처: GenRank.com · 측정 주 · 방법론 v7.3 · 원문 ↗”. 모든 `.src-line` 에 `genrank.com` 링크가 있는지 자동 검사.
- **원문 링크 숨김 없음**: 모바일 포함 `display:none`·`hidden` 없음. 홈 첫 HTML에 GenRank 절대 링크 39개, 사이트 전체 고유 260개(q 46 · e 188 · c 24 · 방법론 · API 문서).
- **빈 결과·지연·오류**: 런타임에 외부 API 를 부르지 않고 스냅샷만 읽음 → 지연 없음. 스냅샷이 없으면 **503** “지금은 순위를 열 수 없습니다” 안내, 빈 순위/빈 응답은 안내 카드. 주간 갱신 실패 시 이전 스냅샷 유지.
- **접근성**: `role="slider"` + `aria-valuenow/valuetext` · 키보드 `←`/`Enter` · 1탭 폴백 · skip 링크 · `prefers-reduced-motion` · 누름 칸 44px↑ · 글자 11px↑ · WCAG 대비 본문 4.5:1↑ (`docs/phone-check.md` §5).

---

## 주간 갱신 구조 (지난주 대비 변동 추적)

```
tools/weekly_refresh.py            매일 00:20 KST (GitHub Actions: 15:20 UTC) — .github/workflows/weekly-refresh.yml
  1) GET /runs?language=ko → 최신 완료 national·ko 주
  2) 지금 data/snapshot.json 의 week_start 보다 새 주가 없으면 종료
  3) 새 주가 있으면
     · data/snapshot.json → data/history/<이전 주>.json  (지난주 비교 보관)
     · tools/fetch_snapshot.py  → data/raw/<새 주>/ (45~60회, 2.2초 간격, 429면 대기 후 재시도)
     · tools/build_snapshot.py  → data/snapshot.json · docs/classify.md
     · tools/make_og.py         → public/og/*.png
     · docs/weekly-refresh-log.md 에 한 줄
  4) 어느 단계에서 실패해도 이전 스냅샷 유지 + 로그(종료코드 0)
```

- **전주 대비**: API의 `previous_rank` 로 각 행에 “전주 N위 유지 / ▲1 / ▼1 / 이번 주 첫 측정”을 표시하고, 카테고리 페이지에 “지난주 1위 ○○ → 이번 주 1위 ○○ (바뀜)” 문구를 붙입니다. 이번 주 1위 교체 1곳(홈시큐리티: 에스원 → ADT캡스), 첫 측정 10곳.
- `data/history/<주>.json` 보관으로 다음 주에는 API `previous_rank` 가 비어도 자체 비교가 가능합니다.
- `model`·`category` 를 화면에 직접 쓰지 않고 스냅샷 JSON 으로 분리 → API 장애·한도 초과 때도 화면이 서지 않습니다.
- 2027-01-03(7.5) · 01-10(8.0) 적용 뒤에 처음으로 갱신이 일어나면, ‘1위가 앱인 10곳’이 실제로 어떻게 바뀌는지 자동으로 같은 자리에 반영됩니다.

---

## 구조

```
work_genrank_valve/
  app.py                 Flask 라우팅 + 캐시·보안 헤더 + 404/503 안내
  valve_data.py          스냅샷 로더 · URL 헬퍼 · D-day · 전주 대비 문구
  valve_classify.py      사람 판정 분류표 90개 + 기준·한계 (코드가 곧 문서)
  valve_render.py        SSR HTML 전부 (홈·분야·카테고리·질문·/found·/design·/how·/checklist·ICS·404/503)
  public/static/         valve.css (26KB) · valve.js (22KB) · favicon.svg
  public/og/             고유 OG 83장 (1200×630)
  data/snapshot.json     화면용 스냅샷 (2026-12-27, 243KB)
  data/raw/2026-12-27/   API v2 원자료 55파일 (rankings 24 · matrix 8 · questions 8 · results 8 · runs …
  data/history/          주간 갱신 때 이전 스냅샷 보관
  api/index.py           Vercel Python entrypoint (rewrites → PATH_INFO 복원)
  vercel.json            rewrites · 보안 헤더
  tools/                 fetch_snapshot · build_snapshot · weekly_refresh · make_og · source_check
                         link_check · phone_audit · test_stability · capture_images
  docs/                  source-check.md · phone-check.md · link-check.md · stability-check.md
                         classify.md · weekly-refresh-log.md · images/*.png
  .github/workflows/weekly-refresh.yml
  README.md · requirements.txt · Procfile · .env.example · .gitignore
```

### 새 저장소 → Vercel 배포 순서 (다음 단계)

1. GitHub 새 공개 저장소(예: `doorfront-first`)를 만들어 이 폴더를 **첫 커밋**으로 올립니다. 기존 `jeongje0927/brandlens`(0158 어젯잔)는 건드리지 않습니다.
2. 저장소 Settings → Secrets and variables → Actions 에 `GENRANK_API_KEY` 를 등록합니다(값은 저장소·파일 어디에도 남기지 않음).
3. Vercel → Add New Project → 이 저장소 import. Environment Variables 에 `PUBLIC_BASE_URL=https://<배포주소>` (canonical·OG 절대 주소) 등록. `vercel.json` 의 rewrites 가 `/field/*`·`/category/*`·`/q/*`·`/ics/*`·`/og/*`·sitemap·robots 를 `api/index.py` 로 보냅니다.
4. 배포 후 `PUBLIC_BASE_URL` 을 실제 주소로 바꿔 `python3 tools/source_check.py` · `link_check.py` 를 한 번 더 돌립니다.
5. 0158 「수정해서 다시 제출」 로 새 저장소 커밋 URL · 새 배포 주소 · 새 시연 영상 · 새 설명을 넣는 것은 **정제님 확인 뒤에** 진행합니다.

---

## 한계 (정직하게)

- 분류는 사람 1인의 판정입니다 — 공식 사업자 분류가 아니며, 근거·확신도·한계를 `docs/classify.md` 에 모두 적었습니다.
- 되묻기 판정은 “이름 0개 응답”만 셉니다. 이름을 1개 이상 부르면서 지역도 묻는 답변은 세지 않았습니다.
- 7.4·7.5(2027-01-03) 적용 뒤 순위 변화는 아직 데이터가 없습니다 — 그때 자동 갱신으로 확인합니다.
- GenRank.com 과 제휴·후원 관계가 없는 독립 작품입니다. 순위·점수·득표·응답 원문은 GenRank.com API v2 응답 그대로이며, 출처를 모든 수치 옆에 표기했습니다.
