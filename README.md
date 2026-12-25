# 평택 서브도메인 (pyeongtaek.hprinter.co.kr) — 6페이지 멀티페이지 구조

2026-12-23 개편: 기존 1장짜리 원페이지 → 6개 URL 다중 페이지 사이트.
(원본 백업: `work/subdomain-sites/backup_20261223_pyeongtaek_multipage/`)

## URL 구성 (GitHub Pages 정적 HTML, 저장소 `printer3248-cpu/hprinter-pyeongtaek`)

| URL | 파일 | 내용 |
|---|---|---|
| `/` | `index.html` | 메인 — 히어로, 핵심 강점, 업종별 추천 요약, 요금 요약, 하위 페이지 허브 카드 |
| `/area/` | `area/index.html` | 설치 현황 · 권역별 안내 (고덕신도시, 비전·소사벌, 평택역·통복, 송탄·서정, 세교·죽백, 포승·청북, 안중·진위) |
| `/pricing/` | `pricing/index.html` | 추천 기종 9종 + PC·노트북 4종 월 렌탈료 전체 안내 |
| `/about/` | `about/index.html` | 마이프린터 회사소개 · A/S 기준(당일/익일 방문·토너 무상·대체기·단기 6개월·보증금 0원·업력 14년 차·전담 엔지니어 5명) |
| `/cases/` | `cases/index.html` | 평택 최근 설치 사례 + 본사 포토후기 링크 |
| `/faq/` | `faq/index.html` | 자주 묻는 질문 13문항 (FAQPage JSON-LD) |

- 모든 페이지 상단 `<header>` 메뉴가 `/`, `/area/`, `/pricing/`, `/about/`, `/cases/`, `/faq/` 로 연결된다.
- 각 페이지 고유 `<title>` · `<meta name="description">` · `<link rel="canonical">` · `og:title` · `og:url` · `BreadcrumbList` JSON-LD 포함.
- 자산은 루트 기준 경로(`/assets/...`)를 쓴다. `CNAME`(pyeongtaek.hprinter.co.kr) · `.nojekyll` · 소유확인 파일 · `robots.txt` 는 저장소 루트에 그대로 둔다.

## 빌드

```bash
python3 work/subdomain-sites/pyeongtaek/build_pyeongtaek.py
```

- 생성: 위 6개 `index.html` + `sitemap.xml`(6 URL, lastmod 2026-12-23) + `llms.txt`
- 수정하지 않음: `assets/style.css`(기존 공통 디자인 그대로), `robots.txt`, `CNAME`, `BingSiteAuth.xml`, `googleb22b42ff89e90191.html`, 파비콘·`logo.jpg`
- 확장 스타일은 `assets/multipage.css` (서브 히어로·브레드크럼·허브 카드·모바일 메뉴/표 보정)에만 있다.
- 공통 `work/subdomain-sites/build.py` 는 `pyeongtaek` 항목을 만나면 이 빌더로 위임하도록 2026-12-23 수정했다(다른 지역 동작은 그대로).
  즉 `python3 work/subdomain-sites/build.py` 를 돌려도 평택은 원페이지로 덮어쓰이지 않는다.

## 주의 (이후 일괄 수정 스크립트)

- `work/subdomain-sites/deploy/update_all_*.py` 같은 일괄 스크립트는 `pyeongtaek/index.html` 한 파일만 고치거나 문자열 치환을 합니다.
  평택의 내용은 `index.html`, `area/`, `pricing/`, `about/`, `cases/`, `faq/` 6개 파일에 나뉘어 있으므로,
  평택에 새 사실을 일괄 반영할 때는 6개 파일 모두(또는 `build_pyeongtaek.py`의 데이터)를 고쳐야 합니다.
