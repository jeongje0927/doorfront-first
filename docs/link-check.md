# 문 앞의 1위 — 링크·페이지 검증 기록

- 대상: 로컬 Flask(스냅샷 2026-12-27 주) · 기준 주소 `https://doorfront-first.vercel.app`
- 사이트맵 페이지 **83개** — 전부 HTTP 200: **예**
- 내부 링크 **49개** (고유) — 200 아닌 것 **0개**
- 화면에 실린 GenRank.com 절대 링크 **260개** (고유) — 형식 위반 **0개**
  - 질문 q/ 46 · 엔티티 e/ 188 · 카테고리 c/ 24 · 방법론 1 · API 문서 1 · 루트 0
- OG 이미지: 참조 83개 고유 · 파일 83장 · 누락 **0**
- GenRank.com 링크가 하나도 없는 페이지(/design 제외): **0** []

## 외부 링크 상태 코드에 대한 메모

- `https://www.genrank.com/ko-kr/c/services-home-plumbing` — 브라우저(Chrome)로 열어 **HTTP 200 · 제목 ‘배관 및 수도 설비업체 GenRank.com 순위’** 확인.
- 같은 패턴의 `/ko-kr/e/<slug>`, `/ko-kr/q/<slug>` 는 GenRank.com 공개 페이지 주소 형식이며, 기존 0158 v14.1 화면에서 같은 형식으로 사용됨.
- 스크립트(curl·requests)로는 GenRank.com 이 자동화 요청에 403/429 를 돌려주어 상태 코드를 스크립트로 재확인하지 못했다(형식·브라우저 확인으로 대체).

## 사이트맵 페이지

| 경로 | HTTP | 바이트 |
|---|---|---|
| `/` | 200 | 55,020 |
| `/found` | 200 | 12,685 |
| `/how` | 200 | 7,191 |
| `/design` | 200 | 6,713 |
| `/checklist` | 200 | 6,499 |
| `/field/plumbing` | 200 | 54,343 |
| `/field/hvac` | 200 | 54,117 |
| `/field/electrical` | 200 | 54,183 |
| `/field/locksmith` | 200 | 54,292 |
| `/field/cleaning` | 200 | 54,027 |
| `/field/handyman` | 200 | 53,677 |
| `/field/move-in` | 200 | 54,209 |
| `/field/junk-removal` | 200 | 53,893 |
| `/category/services-home` | 200 | 20,191 |
| `/category/services-home-cleaning` | 200 | 20,296 |
| `/category/services-home-handyman` | 200 | 20,213 |
| `/category/services-home-remodeling` | 200 | 20,365 |
| `/category/services-home-electrical` | 200 | 20,437 |
| `/category/services-home-hvac` | 200 | 20,360 |
| `/category/services-home-plumbing` | 200 | 20,550 |
| `/category/services-home-move-in` | 200 | 20,456 |
| `/category/services-home-junk-removal` | 200 | 20,501 |
| `/category/services-home-locksmith` | 200 | 20,408 |
| `/category/services-home-laundry` | 200 | 20,481 |
| `/category/services-home-appliance-repair` | 200 | 20,482 |
| `/category/services-home-pest-control` | 200 | 20,479 |
| `/category/services-home-pool` | 200 | 20,438 |
| `/category/services-home-landscaping` | 200 | 20,347 |
| `/category/services-home-painting` | 200 | 20,295 |
| `/category/services-home-roofing` | 200 | 20,471 |
| `/category/services-home-solar` | 200 | 20,509 |
| `/category/services-home-flooring` | 200 | 20,431 |
| `/category/services-home-fencing` | 200 | 20,215 |
| `/category/services-home-energy` | 200 | 20,412 |
| `/category/services-home-homebuilders` | 200 | 20,671 |
| `/category/services-home-windows` | 200 | 20,159 |
| `/category/services-home-security` | 200 | 20,360 |
| `/q/home-plumbing-best-drain-unblocking` | 200 | 6,100 |
| `/q/home-plumbing-best-general-2` | 200 | 5,969 |
| `/q/home-plumbing-transactional-drain-unblocking` | 200 | 6,268 |
| `/q/home-plumbing-best-frozen-pipe` | 200 | 5,992 |
| `/q/home-plumbing-best-leak-detection` | 200 | 5,886 |
| `/q/home-plumbing-best-drain-unblocking-2` | 200 | 5,926 |
| `/q/home-plumbing-best-general` | 200 | 5,713 |
| `/q/home-plumbing-best-pipe-replacement-2` | 200 | 6,062 |
| `/q/home-hvac-best-ac-repair` | 200 | 5,998 |
| `/q/home-hvac-transactional-relocation` | 200 | 5,833 |
| `/q/hvac-services-offer-value-installations-ko` | 200 | 5,749 |
| `/q/home-hvac-best-relocation` | 200 | 5,787 |
| `/q/home-hvac-best-general` | 200 | 5,792 |
| `/q/home-hvac-transactional-system-ac` | 200 | 5,715 |
| `/q/home-hvac-best-boiler` | 200 | 5,714 |
| `/q/home-hvac-best-commercial-hvac` | 200 | 6,068 |
| `/q/home-electrical-transactional-leakage-repair` | 200 | 5,804 |
| `/q/home-electrical-best-leakage-repair` | 200 | 6,065 |
| `/q/home-electrical-transactional-panel-rewiring` | 200 | 5,800 |
| `/q/home-electrical-best-lighting-interior` | 200 | 5,989 |
| `/q/home-electrical-best-lighting-interior-2` | 200 | 5,799 |
| `/q/home-electrical-best-commercial-electrical-2` | 200 | 5,878 |
| `/q/home-electrical-best-general` | 200 | 5,856 |
| `/q/home-electrical-best-panel-rewiring-2` | 200 | 6,022 |
| `/q/home-locksmith-transactional-general` | 200 | 5,833 |
| `/q/home-locksmith-best-general-3` | 200 | 5,889 |
| `/q/home-locksmith-best-general` | 200 | 5,890 |
| `/q/home-cleaning-transactional-move-in-cleaning` | 200 | 5,791 |
| `/q/home-cleaning-best-appliance-cleaning` | 200 | 5,835 |
| `/q/home-cleaning-services-trusted-ko` | 200 | 5,704 |
| `/q/cleaning-services-offer-value-money-ko` | 200 | 5,715 |
| `/q/home-cleaning-best-move-in-cleaning-2` | 200 | 5,726 |
| `/q/home-cleaning-best-regular-cleaning` | 200 | 5,637 |
| `/q/home-cleaning-best-office-cleaning` | 200 | 5,720 |
| `/q/home-cleaning-best-special-cleaning` | 200 | 5,902 |
| `/q/furniture-assembly-wall-mounting-services` | 200 | 5,893 |
| `/q/home-repair-service-brands` | 200 | 5,638 |
| `/q/home-repair-quote-platforms` | 200 | 5,202 |
| `/q/home-move-in-best-general` | 200 | 5,851 |
| `/q/home-move-in-best-general-2` | 200 | 5,785 |
| `/q/home-move-in-best-general-3` | 200 | 5,724 |
| `/q/home-move-in-best-general-4` | 200 | 5,864 |
| `/q/home-move-in-transactional-general` | 200 | 6,028 |
| `/q/bulky-waste-pickup-apps` | 200 | 5,688 |
| `/q/deceased-belongings-cleanup-companies` | 200 | 5,686 |
| `/q/renovation-waste-disposal-companies` | 200 | 5,844 |

## 내부 링크 (고유)

| 링크 | HTTP |
|---|---|
| `/` | 200 |
| `/category/services-home` | 200 |
| `/category/services-home-appliance-repair` | 200 |
| `/category/services-home-cleaning` | 200 |
| `/category/services-home-electrical` | 200 |
| `/category/services-home-energy` | 200 |
| `/category/services-home-fencing` | 200 |
| `/category/services-home-flooring` | 200 |
| `/category/services-home-handyman` | 200 |
| `/category/services-home-homebuilders` | 200 |
| `/category/services-home-hvac` | 200 |
| `/category/services-home-junk-removal` | 200 |
| `/category/services-home-landscaping` | 200 |
| `/category/services-home-laundry` | 200 |
| `/category/services-home-locksmith` | 200 |
| `/category/services-home-move-in` | 200 |
| `/category/services-home-painting` | 200 |
| `/category/services-home-pest-control` | 200 |
| `/category/services-home-plumbing` | 200 |
| `/category/services-home-pool` | 200 |
| `/category/services-home-remodeling` | 200 |
| `/category/services-home-roofing` | 200 |
| `/category/services-home-security` | 200 |
| `/category/services-home-solar` | 200 |
| `/category/services-home-windows` | 200 |
| `/checklist` | 200 |
| `/design` | 200 |
| `/field/cleaning` | 200 |
| `/field/electrical` | 200 |
| `/field/handyman` | 200 |
| `/field/hvac` | 200 |
| `/field/junk-removal` | 200 |
| `/field/locksmith` | 200 |
| `/field/move-in` | 200 |
| `/field/plumbing` | 200 |
| `/found` | 200 |
| `/how` | 200 |
| `/ics/75.ics` | 200 |
| `/q/cleaning-services-offer-value-money-ko` | 200 |
| `/q/furniture-assembly-wall-mounting-services` | 200 |
| `/q/home-cleaning-transactional-move-in-cleaning` | 200 |
| `/q/home-electrical-best-leakage-repair` | 200 |
| `/q/home-electrical-transactional-leakage-repair` | 200 |
| `/q/home-hvac-best-ac-repair` | 200 |
| `/q/home-locksmith-best-general-3` | 200 |
| `/q/home-locksmith-transactional-general` | 200 |
| `/q/home-move-in-best-general` | 200 |
| `/q/home-plumbing-best-drain-unblocking` | 200 |
| `/q/renovation-waste-disposal-companies` | 200 |

## GenRank.com 링크 (고유)

| 링크 | 나온 페이지 수 |
|---|---|
| https://www.genrank.com/data/api | 83 |
| https://www.genrank.com/ko-kr/c/services-home | 34 |
| https://www.genrank.com/ko-kr/c/services-home-appliance-repair | 1 |
| https://www.genrank.com/ko-kr/c/services-home-cleaning | 11 |
| https://www.genrank.com/ko-kr/c/services-home-electrical | 11 |
| https://www.genrank.com/ko-kr/c/services-home-energy | 1 |
| https://www.genrank.com/ko-kr/c/services-home-fencing | 1 |
| https://www.genrank.com/ko-kr/c/services-home-flooring | 1 |
| https://www.genrank.com/ko-kr/c/services-home-handyman | 6 |
| https://www.genrank.com/ko-kr/c/services-home-homebuilders | 1 |
| https://www.genrank.com/ko-kr/c/services-home-hvac | 11 |
| https://www.genrank.com/ko-kr/c/services-home-junk-removal | 6 |
| https://www.genrank.com/ko-kr/c/services-home-landscaping | 1 |
| https://www.genrank.com/ko-kr/c/services-home-laundry | 1 |
| https://www.genrank.com/ko-kr/c/services-home-locksmith | 6 |
| https://www.genrank.com/ko-kr/c/services-home-move-in | 8 |
| https://www.genrank.com/ko-kr/c/services-home-painting | 1 |
| https://www.genrank.com/ko-kr/c/services-home-pest-control | 1 |
| https://www.genrank.com/ko-kr/c/services-home-plumbing | 13 |
| https://www.genrank.com/ko-kr/c/services-home-pool | 1 |
| https://www.genrank.com/ko-kr/c/services-home-remodeling | 1 |
| https://www.genrank.com/ko-kr/c/services-home-roofing | 1 |
| https://www.genrank.com/ko-kr/c/services-home-security | 1 |
| https://www.genrank.com/ko-kr/c/services-home-solar | 1 |
| https://www.genrank.com/ko-kr/c/services-home-windows | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B0%80%EC%A1%B0%EB%9D%A0 | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B0%95%ED%95%9C%EC%84%A4%EB%B9%84 | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B2%8C%EC%9D%B4%ED%8A%B8%EB%A7%A8 | 2 |
| https://www.genrank.com/ko-kr/e/%EA%B2%BD%EB%8F%99%EB%82%98%EB%B9%84%EC%97%94 | 2 |
| https://www.genrank.com/ko-kr/e/%EA%B2%BD%EB%8F%99%EB%8F%84%EC%8B%9C%EA%B0%80%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B3%A0%EA%B5%AC%EB%A0%A4%EC%8B%9C%EC%8A%A4%ED%85%9C | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B3%B5%EA%B0%84%EC%A0%9C%EC%9E%91%EC%86%8C | 33 |
| https://www.genrank.com/ko-kr/e/%EA%B3%B5%EA%B0%84%ED%9C%80%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B5%AC%EC%A0%95%EB%A7%88%EB%A3%A8-%EB%A7%88%EB%A3%A8-%EB%B0%94%EB%8B%A5%EC%9E%AC-%EB%B8%8C%EB%9E%9C%EB%93%9C | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B7%80%EB%9A%9C%EB%9D%BC%EB%AF%B8 | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B7%B8%EB%9E%9C%EB%93%9C%EC%8D%AC%EA%B8%B0%EC%88%A0%EB%8B%A8 | 1 |
| https://www.genrank.com/ko-kr/e/%EA%B8%88%ED%98%B8%EC%A7%80%EB%B6%95%EA%B3%B5%EC%82%AC | 1 |
| https://www.genrank.com/ko-kr/e/%EB%84%A4%EC%98%A4%EB%93%9C%EB%A6%BC | 1 |
| https://www.genrank.com/ko-kr/e/%EB%85%B8%EB%A3%A8 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%85%B8%EB%A3%A8%ED%8E%98%EC%9D%B8%ED%8A%B8 | 33 |
| https://www.genrank.com/ko-kr/e/%EB%88%84%EC%88%98%ED%83%90%EC%A7%80%EC%BD%94%EB%A6%AC%EC%95%84 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8A%98%EB%B4%84%EA%B7%B8%EB%A6%B0 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8B%A4%EC%98%A8%EA%B7%B8%EB%A3%B9 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8B%A5%ED%84%B0%ED%92%80 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8B%A5%ED%84%B0%ED%92%80-dr-pool | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8B%B9%EA%B7%BC | 4 |
| https://www.genrank.com/ko-kr/e/%EB%8B%B9%EC%8B%A0%EC%9D%98-%EC%A7%91%EC%82%AC | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8C%80%EB%A6%AC%EC%A3%BC%EB%B6%80 | 2 |
| https://www.genrank.com/ko-kr/e/%EB%8C%80%EB%A6%BC%EB%B0%94%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8D%94%EC%A1%B4%ED%95%98%EC%9A%B0%EC%A7%95 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8D%98%EC%97%90%EB%93%9C%EC%9B%8C%EB%93%9C | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8D%B0%EC%9D%B4%ED%84%B0%EC%84%B8%EC%9D%B4%EB%B8%8C | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8F%84%EC%96%B4%EA%B0%80%EB%93%9C24 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%8F%84%EC%96%B4%EB%9D%BD119 | 2 |
| https://www.genrank.com/ko-kr/e/%EB%8F%99%ED%99%94%EC%9E%90%EC%97%B0%EB%A7%88%EB%A3%A8 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%91%90%EA%B5%AC%EB%A3%A8 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%91%90%EA%BA%BC%EB%B9%84%ED%95%98%EC%9A%B0%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%94%94%EC%9E%90%EC%9D%B8%EC%97%90%EB%B2%84 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%9D%BC%EC%9D%B4%EC%BB%A4%EC%8A%A4-like-us | 1 |
| https://www.genrank.com/ko-kr/e/%EB%9D%BC%EC%9D%B8%EC%95%A4%EB%9D%BC%EC%9D%B8%EC%A4%84%EB%88%88%EC%8B%9C%EA%B3%B5 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%9F%B0%EB%93%9C%EB%A6%AC%EA%B3%A0 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%A6%AC%EC%8A%A4%ED%86%A0%EB%84%A4-%EC%A1%B0%EB%A5%B4%EB%8B%A4%EB%85%B8 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%A6%B0%EB%82%98%EC%9D%B4 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%A9%80%ED%8B%B0%EB%B0%B0%EA%B4%80%EC%BC%80%EC%96%B4 | 3 |
| https://www.genrank.com/ko-kr/e/%EB%AA%85%EC%A0%95%EB%B3%B4%EA%B8%B0%EC%88%A0 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%AF%B8%EC%86%8C | 34 |
| https://www.genrank.com/ko-kr/e/%EB%AF%B8%EC%8A%A4%ED%84%B0%EB%B3%B4%EC%88%98 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%B0%94%EB%A1%9C%EB%B0%A9%EC%97%AD | 1 |
| https://www.genrank.com/ko-kr/e/%EB%B0%94%EB%A5%B8%EC%A0%84%EA%B8%B0 | 2 |
| https://www.genrank.com/ko-kr/e/%EB%B0%94%EB%A5%B8%EC%A2%85%ED%95%A9%EC%84%A4%EB%B9%84 | 3 |
| https://www.genrank.com/ko-kr/e/%EB%B0%98%EB%8B%AC%EC%82%AC%EC%A0%84%EC%A0%90%EA%B2%80 | 2 |
| https://www.genrank.com/ko-kr/e/%EB%B2%A4%EC%9E%90%EB%AF%BC%EB%AC%B4%EC%96%B4%ED%8E%98%EC%9D%B8%ED%8A%B8 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%B3%B4%EA%B8%88%EC%9E%90%EB%A6%AC%EC%BC%80%EC%96%B4 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%B3%B8%EB%8D%B1%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%B6%84%EB%A6%AC%EC%8F%99 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%B8%8C%EB%A1%9C%EA%B3%B5%EC%A1%B0 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%B9%BC%EA%B8%B0%20%28%EC%95%B1%29 | 1 |
| https://www.genrank.com/ko-kr/e/%EB%B9%BC%EA%B8%B0-%EC%95%B1 | 33 |
| https://www.genrank.com/ko-kr/e/%EC%82%BC%EC%84%B1 | 3 |
| https://www.genrank.com/ko-kr/e/%EC%82%BC%EC%84%B1%EC%A0%84%EC%9E%90-%EC%84%9C%EB%B9%84%EC%8A%A4 | 33 |
| https://www.genrank.com/ko-kr/e/%EC%82%BC%EC%84%B1-%EB%AA%A8%EB%93%88%EB%9F%AC-%EC%A3%BC%ED%83%9D | 1 |
| https://www.genrank.com/ko-kr/e/%EC%82%BC%EC%84%B1-%EC%8A%A4%EB%A7%88%ED%8A%B8-%EB%8F%84%EC%96%B4%EB%9D%BD | 2 |
| https://www.genrank.com/ko-kr/e/%EC%82%BC%EC%84%B1-ai-%EB%AA%A8%EB%93%88%EB%9F%AC-%ED%99%88 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%82%BC%EC%B2%9C%EB%A6%AC | 33 |
| https://www.genrank.com/ko-kr/e/%EC%82%BC%ED%99%94%ED%8E%98%EC%9D%B8%ED%8A%B8 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%84%9C%EC%9A%B8%EB%8F%84%EC%8B%9C%EA%B0%80%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%84%9C%EC%9A%B8%EC%97%90%EB%84%88%EC%A7%80%EA%B3%B5%EC%82%AC | 1 |
| https://www.genrank.com/ko-kr/e/%EC%84%B8%EC%8A%A4%EC%BD%94 | 33 |
| https://www.genrank.com/ko-kr/e/%EC%84%B8%EC%9D%B4%ED%81%B4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%84%B8%EC%A2%85%EC%A7%80%EB%B6%95 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%84%B8%EC%BD%A4-%EB%B3%B4%EC%95%88-%EC%84%9C%EB%B9%84%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%84%B8%ED%83%81%ED%8A%B9%EA%B3%B5%EB%8C%80 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%86%94%EB%9D%BC%ED%85%8C%EB%9D%BC%EC%8A%A4 | 33 |
| https://www.genrank.com/ko-kr/e/%EC%86%94%EB%A6%AC%ED%8B%B0 | 2 |
| https://www.genrank.com/ko-kr/e/%EC%88%98%EC%97%B0%EC%83%81%EC%9E%AC | 33 |
| https://www.genrank.com/ko-kr/e/%EC%88%A8%EA%B3%A0 | 34 |
| https://www.genrank.com/ko-kr/e/%EC%8A%A4%ED%8C%8C%EC%BD%94%EB%A6%AC%EC%95%84 | 33 |
| https://www.genrank.com/ko-kr/e/%EC%8B%AC%EA%B3%A0%EA%B1%B0%EB%91%A0 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%95%84%EB%A5%B4%ED%8B%B0%EB%B0%80%EB%9D%BC%EB%85%B8 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%95%84%EB%A6%AC%ED%95%9C%EC%98%A5 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%95%84%EC%9D%B4%ED%8B%B0%EA%B8%80%EB%A1%9C%EB%B2%8C | 1 |
| https://www.genrank.com/ko-kr/e/%EC%95%84%ED%8C%8C%ED%8A%B8%EB%A9%98%ED%84%B0%EB%A6%AC | 1 |
| https://www.genrank.com/ko-kr/e/%EC%95%BC%ED%92%88 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%97%90%EC%8A%A4%EC%9B%90 | 2 |
| https://www.genrank.com/ko-kr/e/%EC%97%90%EC%BD%94%ED%94%84%EB%A0%8C%EC%A6%88 | 2 |
| https://www.genrank.com/ko-kr/e/%EC%97%90%EC%BD%94%ED%94%BC%ED%94%8C | 1 |
| https://www.genrank.com/ko-kr/e/%EC%97%98%ED%86%A0%EB%A1%9C | 1 |
| https://www.genrank.com/ko-kr/e/%EC%97%AC%EA%B8%B0%EB%A1%9C | 2 |
| https://www.genrank.com/ko-kr/e/%EC%98%81%EB%A6%BC | 1 |
| https://www.genrank.com/ko-kr/e/%EC%98%88%EB%8B%B4%EC%9C%A0%ED%92%88%EC%A0%95%EB%A6%AC | 2 |
| https://www.genrank.com/ko-kr/e/%EC%98%88%EC%8A%A4%EC%BD%94 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%98%A4%EB%8A%98%EC%88%98%EA%B1%B0 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%98%A4%EB%8A%98%EC%9D%98%EC%A7%91 | 34 |
| https://www.genrank.com/ko-kr/e/%EC%98%A4%EC%84%B1%EC%A3%BC%ED%83%9D%EA%B0%9C%EB%B0%9C | 1 |
| https://www.genrank.com/ko-kr/e/%EC%98%A4%ED%81%B0%ED%8A%B8%EB%A6%AC | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9A%B0%EB%A6%AC%ED%99%88 | 2 |
| https://www.genrank.com/ko-kr/e/%EC%9A%B0%EC%95%84%ED%95%9C%EC%A0%95%EB%A6%AC | 3 |
| https://www.genrank.com/ko-kr/e/%EC%9A%B0%EC%9D%BC%EC%9D%B4%EC%97%94%EC%94%A8-%EC%A3%BC%EC%8B%9D%ED%9A%8C%EC%82%AC | 2 |
| https://www.genrank.com/ko-kr/e/%EC%9B%8C%EC%8B%9C%EC%97%94%EC%A1%B0%EC%9D%B4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9B%8C%EC%8B%9C%EC%97%94%EC%A1%B0%EC%9D%B4-%EB%A9%A4%EB%B2%84%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9B%8C%ED%84%B0%EC%BC%80%EC%9D%B4-water-k | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9B%8C%ED%84%B0%ED%81%B4%EB%A6%B0 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9B%8C%ED%84%B0%ED%99%80%EB%A6%AC%EB%8D%B0%EC%9D%B4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9B%94%EB%93%9C%ED%81%AC%EB%A6%AC%EB%8B%9D | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9C%A0%EB%B0%98%EC%9E%A5%EC%8A%A4%ED%8B%B8%EB%B0%A9%EC%88%98 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9D%B4%EA%B1%B4%EB%A7%88%EB%A3%A8 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9D%B4%EC%A7%80%ED%8F%B4%EB%94%A9 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9D%B4%ED%91%B8%EB%A5%B8%ED%99%98%EA%B2%BD-%ED%9D%B0%EA%B0%9C%EB%AF%B8-%EC%86%94%EB%A3%A8%EC%85%98-%EC%84%BC%ED%84%B0 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9E%85%EC%A3%BC%EA%B3%A0%EC%88%98 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9E%90%EB%B0%94%EB%93%9C%EB%A6%BC-%EB%B0%A9%EC%97%AD%EC%97%85%EC%B2%B4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9E%90%EC%9D%B4%EA%B0%80%EC%9D%B4%EC%8A%A4%ED%8A%B8 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%9E%AC%ED%98%84%ED%95%98%EB%8A%98%EC%B0%BD | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A0%84%EA%B8%B0%EC%82%BC%EC%B4%8C | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A0%84%EA%B8%B0%EC%B9%9C%EA%B5%AC%EB%93%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A3%BC%EB%AA%A9%EC%94%A8%EC%A7%80%EC%95%8C | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A3%BC-%EC%84%9C%EC%9A%B8%EC%A1%B0%EA%B2%BD | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A3%BC-%EC%97%90%EB%94%94%EC%8A%A8%EC%9D%B4%EC%95%A4%EC%94%A8 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A3%BC-%ED%95%98%EB%82%98%EC%9D%B4%EC%97%94%EC%A7%80 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A4%91%EC%95%99%EA%B0%95%EC%9E%AC | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A7%80%EA%B5%AC%ED%95%98%EB%8B%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A7%80%EB%B6%95%EA%B3%B5%EC%82%AC%EC%BD%94%EB%A6%AC%EC%95%84 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A7%80%EB%B6%95%EB%AA%85%EA%B0%80 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A7%81%EB%B0%A9-%EC%8A%A4%EB%A7%88%ED%8A%B8%ED%99%88-smart-home-service | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A7%91%EA%B3%A0 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%A7%91%EB%8B%A5 | 3 |
| https://www.genrank.com/ko-kr/e/%EC%A7%95%ED%81%AC-%EC%86%94%EB%9D%BC | 1 |
| https://www.genrank.com/ko-kr/e/%EC%B0%B8%EC%9A%B0%EB%A6%AC%EA%B1%B4%EC%84%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%B0%B8%EC%9A%B0%EB%A6%AC%EA%B1%B4%EC%B6%95%EC%82%AC%EC%82%AC%EB%AC%B4%EC%86%8C | 1 |
| https://www.genrank.com/ko-kr/e/%EC%B2%AD%EC%86%8C%EC%97%B0%EA%B5%AC%EC%86%8C | 2 |
| https://www.genrank.com/ko-kr/e/%EC%BB%A4%EB%B2%84%EB%A7%81-%EC%88%98%EA%B1%B0-%EC%84%9C%EB%B9%84%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%BC%80%EC%96%B4%EC%9B%90 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%BC%80%ED%84%B0 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%BD%94%EB%A7%A5%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%BD%94%EC%9B%90%EC%97%90%EB%84%88%EC%A7%80%EC%84%9C%EB%B9%84%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%BF%A0%EC%BF%A0 | 1 |
| https://www.genrank.com/ko-kr/e/%EC%BF%A0%ED%8C%A1 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%81%AC%EB%A6%B0%EC%97%90%EC%9D%B4%EB%93%9C | 1 |
| https://www.genrank.com/ko-kr/e/%ED%81%AC%EB%A6%B0%ED%86%A0%ED%94%BC%EC%95%84 | 33 |
| https://www.genrank.com/ko-kr/e/%ED%81%AC%EB%A6%B0%ED%86%A0%ED%94%BC%EC%95%84-%EC%BD%94%EC%9D%B8%EC%9B%8C%EC%8B%9C | 1 |
| https://www.genrank.com/ko-kr/e/%ED%81%B4%EB%A6%B0%EB%B2%A8 | 2 |
| https://www.genrank.com/ko-kr/e/%ED%81%B4%EB%A6%B0%EC%95%A4%EC%A0%9C%EC%9D%B4 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%82%A4%ED%8D%BC%EC%8A%A4%EC%BD%94%EB%A6%AC%EC%95%84 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%8A%B9%EC%88%98%EC%B2%AD%EC%86%8C%EC%97%90%EB%B2%84%EA%B7%B8%EB%A6%B0 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%8C%A8%ED%94%BC%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%8D%BC%ED%8C%A9%ED%8A%B8%EC%95%84%EC%BF%A0%EC%95%84 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%8E%98%EC%9D%B8%ED%8A%B8%EB%9E%A9-paint-lab | 1 |
| https://www.genrank.com/ko-kr/e/%ED%8F%AC%EC%8A%A4%EC%BD%94%EC%A7%80%EB%B6%95%EA%B3%B5%EC%82%AC | 33 |
| https://www.genrank.com/ko-kr/e/%ED%8F%B4%EB%A6%AC%EC%BB%B4%ED%8D%BC%EB%8B%88 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%92%80%EC%BC%80%EC%96%B4 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%98%EB%82%98%EB%B0%A9%EC%97%AD | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%98%EC%88%98%EA%B5%AC%EC%9D%98-%EC%A0%9C%EC%99%95 | 3 |
| https://www.genrank.com/ko-kr/e/%ED%95%98%EC%9D%80%EC%A0%84%EA%B8%B0%EA%B3%B5%EC%82%AC | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%98%EC%9D%B4%ED%94%88%EB%94%94%EC%9E%90%EC%9D%B8 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EA%B5%AD%EB%B0%A9%EC%97%AD%ED%98%91%ED%9A%8C | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EA%B5%AD%EC%97%90%EB%84%88%EC%A7%80%EA%B3%B5%EB%8B%A8 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EA%B5%AD%EC%97%90%EB%84%88%EC%A7%80%EA%B3%B5%EB%8B%A8-%EC%8B%A0%EC%9E%AC%EC%83%9D%EC%97%90%EB%84%88%EC%A7%80%EC%84%BC%ED%84%B0 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EA%B5%AD%EC%A0%84%EA%B8%B0%EA%B3%B5%EC%82%AC%ED%98%91%ED%9A%8C | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EA%B5%AD%EC%A0%84%EB%A0%A5%EA%B3%B5%EC%82%AC | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EA%B5%AD%EC%A3%BC%ED%83%9D%EA%B2%80%EC%82%AC | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EA%B5%AD%EC%A7%80%EC%97%AD%EB%82%9C%EB%B0%A9%EA%B3%B5%EC%82%AC | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EA%B5%AD%ED%83%9C%EC%96%91%EA%B4%91%EA%B3%B5%EC%82%AC%ED%98%91%ED%9A%8C | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EC%83%98 | 4 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EC%83%98%EB%A6%AC%ED%95%98%EC%9A%B0%EC%8A%A4 | 2 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EC%83%98%EB%B0%94%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EC%84%B1%ED%8F%B4%EB%94%A9 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%EC%8A%A4%ED%81%B4%EB%A6%B0 | 2 |
| https://www.genrank.com/ko-kr/e/%ED%95%9C%ED%99%94%ED%81%90%EC%85%80 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%95%B4%EC%A4%8C | 1 |
| https://www.genrank.com/ko-kr/e/%ED%97%A4%EC%9D%B4%ED%99%88 | 1 |
| https://www.genrank.com/ko-kr/e/%ED%98%84%EB%8C%80-l-c | 2 |
| https://www.genrank.com/ko-kr/e/%ED%99%88%EC%B2%B4%ED%81%AC | 2 |
| https://www.genrank.com/ko-kr/e/%ED%99%88%ED%94%84%EB%A1%9C | 1 |
| https://www.genrank.com/ko-kr/e/%ED%99%A9%EB%91%90%EC%A7%84%EA%B1%B4%EC%B6%95%EC%82%AC%EC%82%AC%EB%AC%B4%EC%86%8C | 1 |
| https://www.genrank.com/ko-kr/e/abc%EC%A1%B0%EA%B2%BD | 33 |
| https://www.genrank.com/ko-kr/e/adt%EC%BA%A1%EC%8A%A4 | 33 |
| https://www.genrank.com/ko-kr/e/e1 | 1 |
| https://www.genrank.com/ko-kr/e/gs%ED%8C%8C%EC%9B%8C | 1 |
| https://www.genrank.com/ko-kr/e/js%ED%8F%B4%EB%94%A9%EB%8F%84%EC%96%B4 | 1 |
| https://www.genrank.com/ko-kr/e/kcc | 3 |
| https://www.genrank.com/ko-kr/e/kcc%EA%B8%80%EB%9D%BC%EC%8A%A4-%ED%99%88%EC%94%A8%EC%94%A8-%EC%9D%B8%ED%85%8C%EB%A6%AC%EC%96%B4 | 1 |
| https://www.genrank.com/ko-kr/e/kcc-%EA%B8%80%EB%9D%BC%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/kt | 1 |
| https://www.genrank.com/ko-kr/e/kt%ED%85%94%EB%A0%88%EC%BA%85 | 2 |
| https://www.genrank.com/ko-kr/e/lg%EC%A0%84%EC%9E%90 | 3 |
| https://www.genrank.com/ko-kr/e/lg%EC%A0%84%EC%9E%90-%EC%84%9C%EB%B9%84%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/lg-%EC%8A%A4%EB%A7%88%ED%8A%B8%EC%BD%94%ED%8B%B0%EC%A7%80 | 1 |
| https://www.genrank.com/ko-kr/e/lg-u | 1 |
| https://www.genrank.com/ko-kr/e/lx%ED%95%98%EC%9A%B0%EC%8B%9C%EC%8A%A4 | 33 |
| https://www.genrank.com/ko-kr/e/simplisafe-2 | 1 |
| https://www.genrank.com/ko-kr/e/sj%EC%A7%95%ED%81%AC%EC%A7%80%EB%B6%95%EA%B3%B5%EC%82%AC | 1 |
| https://www.genrank.com/ko-kr/e/sk%EA%B0%80%EC%8A%A4 | 1 |
| https://www.genrank.com/ko-kr/e/sk%EB%B8%8C%EB%A1%9C%EB%93%9C%EB%B0%B4%EB%93%9C | 1 |
| https://www.genrank.com/ko-kr/e/sk-shieldus | 1 |
| https://www.genrank.com/ko-kr/q/bulky-waste-pickup-apps | 1 |
| https://www.genrank.com/ko-kr/q/cleaning-services-offer-value-money-ko | 2 |
| https://www.genrank.com/ko-kr/q/deceased-belongings-cleanup-companies | 1 |
| https://www.genrank.com/ko-kr/q/furniture-assembly-wall-mounting-services | 2 |
| https://www.genrank.com/ko-kr/q/home-cleaning-best-appliance-cleaning | 1 |
| https://www.genrank.com/ko-kr/q/home-cleaning-best-move-in-cleaning-2 | 1 |
| https://www.genrank.com/ko-kr/q/home-cleaning-best-office-cleaning | 1 |
| https://www.genrank.com/ko-kr/q/home-cleaning-best-regular-cleaning | 1 |
| https://www.genrank.com/ko-kr/q/home-cleaning-best-special-cleaning | 1 |
| https://www.genrank.com/ko-kr/q/home-cleaning-services-trusted-ko | 1 |
| https://www.genrank.com/ko-kr/q/home-cleaning-transactional-move-in-cleaning | 2 |
| https://www.genrank.com/ko-kr/q/home-electrical-best-commercial-electrical-2 | 1 |
| https://www.genrank.com/ko-kr/q/home-electrical-best-general | 1 |
| https://www.genrank.com/ko-kr/q/home-electrical-best-leakage-repair | 2 |
| https://www.genrank.com/ko-kr/q/home-electrical-best-lighting-interior | 1 |
| https://www.genrank.com/ko-kr/q/home-electrical-best-lighting-interior-2 | 1 |
| https://www.genrank.com/ko-kr/q/home-electrical-best-panel-rewiring-2 | 1 |
| https://www.genrank.com/ko-kr/q/home-electrical-transactional-leakage-repair | 2 |
| https://www.genrank.com/ko-kr/q/home-electrical-transactional-panel-rewiring | 1 |
| https://www.genrank.com/ko-kr/q/home-hvac-best-ac-repair | 2 |
| https://www.genrank.com/ko-kr/q/home-hvac-best-boiler | 1 |
| https://www.genrank.com/ko-kr/q/home-hvac-best-commercial-hvac | 1 |
| https://www.genrank.com/ko-kr/q/home-hvac-best-general | 1 |
| https://www.genrank.com/ko-kr/q/home-hvac-best-relocation | 1 |
| https://www.genrank.com/ko-kr/q/home-hvac-transactional-relocation | 1 |
| https://www.genrank.com/ko-kr/q/home-hvac-transactional-system-ac | 1 |
| https://www.genrank.com/ko-kr/q/home-locksmith-best-general | 1 |
| https://www.genrank.com/ko-kr/q/home-locksmith-best-general-3 | 2 |
| https://www.genrank.com/ko-kr/q/home-locksmith-transactional-general | 2 |
| https://www.genrank.com/ko-kr/q/home-move-in-best-general | 2 |
| https://www.genrank.com/ko-kr/q/home-move-in-best-general-2 | 1 |
| https://www.genrank.com/ko-kr/q/home-move-in-best-general-3 | 1 |
| https://www.genrank.com/ko-kr/q/home-move-in-best-general-4 | 1 |
| https://www.genrank.com/ko-kr/q/home-move-in-transactional-general | 1 |
| https://www.genrank.com/ko-kr/q/home-plumbing-best-drain-unblocking | 3 |
| https://www.genrank.com/ko-kr/q/home-plumbing-best-drain-unblocking-2 | 1 |
| https://www.genrank.com/ko-kr/q/home-plumbing-best-frozen-pipe | 1 |
| https://www.genrank.com/ko-kr/q/home-plumbing-best-general | 1 |
| https://www.genrank.com/ko-kr/q/home-plumbing-best-general-2 | 1 |
| https://www.genrank.com/ko-kr/q/home-plumbing-best-leak-detection | 1 |
| https://www.genrank.com/ko-kr/q/home-plumbing-best-pipe-replacement-2 | 1 |
| https://www.genrank.com/ko-kr/q/home-plumbing-transactional-drain-unblocking | 1 |
| https://www.genrank.com/ko-kr/q/home-repair-quote-platforms | 1 |
| https://www.genrank.com/ko-kr/q/home-repair-service-brands | 1 |
| https://www.genrank.com/ko-kr/q/hvac-services-offer-value-installations-ko | 1 |
| https://www.genrank.com/ko-kr/q/renovation-waste-disposal-companies | 2 |
| https://www.genrank.com/methodology | 35 |
