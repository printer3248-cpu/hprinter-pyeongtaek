#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""평택 서브도메인(pyeongtaek.hprinter.co.kr) 6페이지 멀티페이지 빌더 (2026-12-23).

기존 1장짜리 원페이지(work/subdomain-sites/build.py 산출물)를 6개 URL의 정적 사이트로 개편한다.
  /          index.html
  /area/     area/index.html      설치 현황 · 권역별 안내
  /pricing/  pricing/index.html   추천 기종 · 월 렌탈료 전체 안내
  /about/    about/index.html     회사소개 · A/S 기준
  /cases/    cases/index.html     평택 최근 설치 사례
  /faq/      faq/index.html       자주 묻는 질문 (FAQ)
  sitemap.xml                    6개 URL (lastmod 2026-12-23)
  llms.txt                       기존 내용 + 페이지 안내 + PC·노트북 4종

공통 build.py / regions_data.py / _assets 는 건드리지 않는다.
기존 디자인 assets/style.css 는 그대로 두고 assets/multipage.css 를 덧입힌다.
robots.txt · CNAME · 소유확인 파일 · 파비콘 · logo.jpg 는 이 스크립트가 수정하지 않는다.

사용법: python3 work/subdomain-sites/pyeongtaek/build_pyeongtaek.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://pyeongtaek.hprinter.co.kr"

# Google Analytics 4 (2026-12-26 생성) — 마이프린터(hprinter.co.kr) 측정 ID. 평택 6개 페이지 공통 적용.
GA4_SNIPPET = """<!-- Google tag (gtag.js) — GA4 마이프린터 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-EZV12S2197"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-EZV12S2197');
</script>
"""
PHONE = "010-2966-9719"
TEL = "01029669719"
KAKAO = "https://pf.kakao.com/_JBNxaj/chat"
GUIDE_URL = "https://guide.hprinter.co.kr/"
HQ_HOME = "https://hprinter.co.kr/"
HQ_RENTAL = "https://hprinter.co.kr/category/%EB%A0%8C%ED%83%88%EC%83%81%ED%92%88/159/"
HQ_GALLERY_LIST = "https://www.hprinter.co.kr/board/gallery/list.html?board_no=8"
HQ_PYEONGTAEK = "https://hprinter.co.kr/category/%ED%8F%89%ED%83%9D%EB%B3%B5%ED%95%A9%EA%B8%B0%EB%A0%8C%ED%83%88/299/"
NAVER_VERIFY = "7e17aa71c3fb8afd284dc06b638e04024933a152"
MSVALIDATE = "826EBB0CC29E3A2448D078DC29265871"
LASTmod = "2026-12-25"
OG_IMAGE = DOMAIN + "/assets/logo.jpg"
LOGO = DOMAIN + "/assets/logo.jpg"

# --------------------------------------------------------------------------- 데이터
# 기종 10종 — (이름, 칩, 월 렌탈료 문자열, 숫자, 기본매수, 특징 목록, 추천 용도)
MODELS = [
    ("캐논 흑백 레이저 소형 프린터", "소량 입문 · 흑백 레이저", "20,000원", 20000, "월 100매",
     ["흑백 레이저 인쇄 (A4 · 소형 데스크톱)", "3년 약정 기본 · 2년 약정 +20,000원", "정품 토너 무상 (용지 제외)"],
     "1~2인 사무실·개인 사업자·보조 프린터, 월 100매 내외 소량 출력"),
    ("엡손 L6191 A4 컬러 무한잉크 복합기", "소량 입문 · A4 컬러 무한잉크", "25,000원", 25000, "월 100매",
     ["A4 컬러 무한잉크 인쇄·복사·스캔", "5년 약정 기본 · 월 25,000원~", "정품 잉크 무상 (용지 제외)"],
     "1~3인 소형 사무실·개인 사업자·학원·가정겸용, 월 100매 내외 소량 컬러 출력"),
    ("HP 오피스젯 8710", "A4 컬러 무한잉크", "30,000원", 30000, "500매",
     ["컬러 인쇄·복사·스캔·팩스", "무한잉크 방식", "A4 데스크톱"],
     "고덕·소사벌 어린이집, 컬러 안내문이 잦은 곳"),
    ("캐논 GX7192", "A4 컬러 무한잉크", "35,000원", 35000, "500매",
     ["컬러 인쇄·복사·스캔·팩스", "잉크탱크 방식", "A4 데스크톱"],
     "고덕신도시 오피스·스타트업, 컬러 제안서가 많은 곳"),
    ("교세라 5526", "A4 컬러 레이저", "40,000원", 40000, "흑백 100 · 컬러 100",
     ["컬러 인쇄·복사·스캔·팩스", "레이저 방식", "A4 데스크톱"],
     "평택역 부동산·상가, 문서 위주 사무실"),
    ("캐논 MF237", "A4 흑백 레이저", "40,000원", 40000, "흑백 500매",
     ["흑백 인쇄·복사·스캔·팩스", "레이저 방식", "A4 데스크톱"],
     "포승·청북 물류·제조 현장, 흑백 다량 출력"),
    ("신도리코 D321", "A3 컬러 레이저 신품", "50,000원", 50000, "흑백 1,000 · 컬러 100",
     ["A3 컬러 인쇄·복사·스캔", "스탠드형", "신품 공급"],
     "송탄·서정리 학원, A3 시험지를 뽑는 교습소"),
    ("HP 디자인젯 T250", "A1·A2 플로터", "60,000원", 60000, "500매",
     ["A1·A2 도면 출력", "대형 롤 용지", "도면·설계용"],
     "평택 건설현장·설계 사무소"),
    ("캐논 iR C3222", "A3 컬러 레이저", "80,000원", 80000, "흑백 1,000 · 컬러 100",
     ["A3 컬러 인쇄·복사·스캔·팩스", "자동 양면·ADF", "스탠드형"],
     "청북·포승 산업단지, 도면·성적서가 많은 곳"),
    ("캐논 iR C3226", "A3 컬러 레이저", "90,000원", 90000, "흑백 1,000 · 컬러 100",
     ["A3 컬러 인쇄·복사·스캔·팩스", "분당 26매", "자동 양면·ADF"],
     "소사벌·비전동 병원·의원, 접수 서류가 많은 곳"),
]

# PC·노트북 4종 — (이름, 3년, 2년, 특징, 용도)
PCS = [
    ("사무용 PC 가성비", "29,000원", "34,000원",
     ["사무용 데스크톱 PC", "3년 약정 월 29,000원 · 2년 약정 월 34,000원", "복합기와 같은 날 설치"],
     "사무·회계·문서 작업이 많은 1~2인 사무실"),
    ("PC 고급", "49,000원", "54,000원",
     ["고급 사양 데스크톱 PC", "모니터 추가 +10,000원", "3년 약정 월 49,000원 · 2년 약정 월 54,000원"],
     "고사양 업무·디자인 사무실"),
    ("15인치 노트북 가성비", "35,000원", "40,000원",
     ["15인치 노트북", "3년 약정 월 35,000원 · 2년 약정 월 40,000원", "복합기와 함께 설치"],
     "외근·현장 업무가 있는 사무실"),
    ("경량 노트북 고급", "55,000원", "60,000원",
     ["경량 노트북", "3년 약정 월 55,000원 · 2년 약정 월 60,000원", "복합기와 함께 설치"],
     "휴대가 많은 임원·영업 사무실"),
]

# 업종별 추천 (메인 요약 표) — (업종·규모, 주요 출력, 추천 기종, 월 렌탈료)
INDUSTRIES = [
    ("고덕신도시 오피스·스타트업", "계약서·안내물 컬러, 스캔 공유", "캐논 GX7192", "35,000원"),
    ("포승·평택항 물류·운송", "거래명세서·운송서류 흑백 다량", "캐논 MF237", "40,000원"),
    ("청북·포승 제조·산업단지", "도면·검사성적서 A3 컬러", "캐논 iR C3222", "80,000원"),
    ("소사벌·비전동 병원·의원", "처방전·접수 서류, 빠른 출력", "캐논 iR C3226", "90,000원"),
    ("송탄·서정리 학원·교습소", "반별 시험지 A3 양면", "신도리코 D321", "50,000원"),
    ("고덕·소사벌 어린이집·유치원", "컬러 사진·안내문, 소량 다품목", "HP 오피스젯 8710", "30,000원"),
    ("평택역 부동산·상가 사무실", "계약서·등기부 양면 스캔", "교세라 5526", "40,000원"),
    ("평택 건설현장·설계 사무실", "A1 도면, 현장 서류", "HP 디자인젯 T250", "60,000원"),
]

# 권역 7곳 — (권역명, 설명, 추천 기종)
DONGS = [
    ("고덕동·고덕면(고덕신도시)",
     "고덕국제화계획지구의 신축 오피스와 아파트 상권. 계약서·안내물 컬러 출력과 스캔 공유가 많습니다. 신축 단지·오피스는 반입 규정과 엘리베이터 사용 시간을 설치 전에 확인합니다.",
     "캐논 GX7192 · HP 오피스젯 8710"),
    ("비전동·소사벌",
     "병원·의원·학원과 상가 사무실이 밀집한 권역. 처방전·접수 서류와 반별 시험지 출력이 겹칩니다.",
     "캐논 iR C3226 · 신도리코 D321"),
    ("평택역·통복동·평택동",
     "평택역을 중심으로 한 전통 상권과 부동산·세무 사무실. 계약서·등기부 양면 스캔과 A4 문서가 중심입니다.",
     "교세라 5526 · 캐논 MF237"),
    ("송탄·서정동·지산동",
     "오래된 상권과 학원가. 시험지 A3 양면과 안내문 출력이 잦습니다.",
     "신도리코 D321 · 교세라 5526"),
    ("세교동·죽백동",
     "고덕신도시 배후 주거 단지의 어린이집·소규모 사무실. 컬러 안내문과 사진 출력이 잦습니다.",
     "HP 오피스젯 8710"),
    ("포승읍·청북읍",
     "평택항·산업단지 물류·제조 현장. 먼지가 많고 전원·네트워크 환경이 사무실과 다른 곳도 있어 흑백 레이저 복합기가 안정적입니다. 거래명세서·운송서류 흑백 다량이 중심입니다.",
     "캐논 MF237"),
    ("안중읍·진위면",
     "상가와 소규모 사무실, 건설현장 사무실. A1 도면이 필요하면 플로터를 따로 둡니다.",
     "캐논 MF237 · HP 디자인젯 T250"),
]

# 권역별 요약 표 — (권역·주요 업종, 많이 뽑는 문서, 추천 기종, 월 렌탈료)
AREA_TABLE = [
    ("고덕동·고덕면(고덕신도시) — 신축 오피스·아파트 상권", "계약서·안내물 컬러, 스캔 공유", "캐논 GX7192 · HP 오피스젯 8710", "30,000원~"),
    ("비전동·소사벌 — 병원·의원·학원·상가", "처방전·접수 서류, 시험지", "캐논 iR C3226 · 신도리코 D321", "50,000원~"),
    ("평택역·통복동·평택동 — 전통 상권·부동산·세무", "계약서·등기부 양면 스캔, A4 문서", "교세라 5526 · 캐논 MF237", "40,000원~"),
    ("송탄·서정동·지산동 — 상권·학원가", "시험지 A3 양면, 안내문", "신도리코 D321 · 교세라 5526", "50,000원~"),
    ("세교동·죽백동 — 주거 단지 어린이집·소규모 사무실", "컬러 안내문·사진", "HP 오피스젯 8710", "30,000원~"),
    ("포승읍·청북읍 — 평택항·산업단지 물류·제조", "거래명세서·운송서류 흑백 다량", "캐논 MF237", "40,000원~"),
    ("안중읍·진위면 — 상가·소규모 사무실·건설현장", "A1 도면, 현장 서류", "캐논 MF237 · HP 디자인젯 T250", "40,000원~"),
]

CASES = [
    ("평택 디자인사무실 복합기렌탈", "2026-12-20",
     "평택 디자인사무소에 A3 컬러 시안과 제안서 출력에 맞춘 복합기를 설치했습니다.",
     "https://www.hprinter.co.kr/board/gallery/read.html?no=35687&board_no=8"),
    ("평택 사무실 복합기렌탈", "2026-12-03",
     "평택 사무실에 문서 출력과 스캔 공유에 맞춘 복합기를 설치했습니다.",
     "https://www.hprinter.co.kr/board/gallery/read.html?no=35632&board_no=8"),
]

# 운영 기준 7항목
STANDARDS = [
    ("A/S 방문", "평일 09:00~18:00 운영. 낮 12시(정오) 이전 접수 건은 당일 방문, 낮 12시 이후 접수 건은 익일 방문."),
    ("업력·방문 A/S 인력", "업력 14년 차 · 전담 엔지니어 5명 보유. 대부분 1~2인 소규모 업체와 달리 직원이 많아 빠르고 안정적인 방문 A/S가 가능합니다."),
    ("토너·소모품", "기본 택배 발송, 긴급 시 직접 방문 전달. 정품 토너·잉크·드럼 등 소모품 무상 지원(용지 제외)."),
    ("대체기 지원", "수리가 오래 걸릴 경우 대체기 교체 지원."),
    ("복합기 단기 렌탈", "최소 6개월부터 가능. 설치비·출장비·회수비 무료."),
    ("약정 만료 교체", "기존 장비 철수·새 장비 설치 일정을 맞춰 끊김 없이 교체 가능."),
    ("보증금", "없음 (0원 · 무보증). 렌탈 계약 시 보증금을 받지 않으며, 경쟁사 일부가 요구하는 10~30만 원대 보증금 부담이 없습니다."),
]

FAQ = [
    ("고덕신도시와 소사벌도 설치되나요?",
     "네. 고덕·평택역·비전·소사벌·송탄·서정리·포승·안중·청북·진위까지 평택 전 지역에 방문 설치합니다. 신축 단지와 오피스는 반입 규정과 엘리베이터 사용 시간을 설치 전에 확인합니다."),
    ("포승 물류센터 현장에도 A/S가 되나요?",
     "포승·청북의 산업단지와 물류센터를 직접 방문합니다. 출장비는 무료이고, 현장 담당자 연락처를 알려 주시면 방문 일정을 맞춰 잡습니다. 수리·상담 시간은 평일 09:00~18:00이며, 낮 12시(정오) 이전 접수 건은 당일 방문, 낮 12시 이후 접수 건은 익일 방문합니다."),
    ("물류센터라 거래명세서를 하루에 수백 장 뽑습니다.",
     "흑백 다량에는 기본매수 흑백 500매인 캐논 MF237(월 40,000원)이나 기본매수 흑백 1,000매인 A3 복합기를 권합니다. 기본매수를 넘긴 인쇄는 흑백 장당 10원이 기본 기준입니다."),
    ("대형 도면용 플로터도 렌탈하나요?",
     "네. HP 디자인젯 T250(A1·A2, 기본매수 500매, 월 60,000원)을 렌탈합니다. 복합기와 함께 필요하면 같은 상담에서 조건을 정리해 드립니다."),
    ("어린이집인데 컬러 안내문이 많습니다.",
     "월 100매 내외 소량 컬러라면 엡손 L6191 A4 컬러 무한잉크 복합기(기본매수 월 100매 · 5년 약정 · 월 25,000원~)가 가장 저렴한 컬러 입문 기종입니다. 컬러를 500매까지 넉넉히 뽑는다면 무한잉크 방식인 HP 오피스젯 8710(기본매수 500매, 월 30,000원)이나 캐논 GX7192(기본매수 500매, 월 35,000원)가 맞습니다. 소모품은 렌탈료에 포함되고 용지값만 별도입니다."),
    ("평택 월 렌탈료에 부가세(VAT)가 포함되나요?",
     "아니요. 모든 월 렌탈료는 부가세(VAT) 별도 금액입니다. 세금계산서 발행이 가능하며 렌탈료는 사업 경비로 처리하실 수 있습니다."),
    ("평택 외 다른 지역도 방문 수리가 가능한가요?",
     "네. 전국 렌탈 및 전국 지점 방문 수리가 가능합니다. 수리·상담 시간은 평일 09:00~18:00이며, 낮 12시(정오) 이전 접수 건은 당일 방문, 낮 12시 이후 접수 건은 익일 방문합니다. 전화·원격 지원 후 기사가 방문합니다."),
    ("A/S를 접수하면 언제 방문하나요?",
     "평일 09:00~18:00 운영하며, 낮 12시(정오) 이전 접수 건은 당일 방문, 낮 12시 이후 접수 건은 익일 방문합니다. 전화·원격으로 증상을 먼저 확인한 뒤 기사가 방문하고, 수리가 오래 걸릴 경우 대체기 교체를 지원합니다."),
    ("업력과 방문 A/S 인력은 어떻게 되나요?",
     "마이프린터는 업력 14년 차 복합기 렌탈 업체로, 전담 엔지니어 5명을 보유하고 있습니다. 대부분 1~2인 소규모로 운영되어 A/S 대응이 늦어지는 업체와 달리 직원이 많아 빠르고 안정적인 방문 A/S가 가능합니다. A/S는 평일 09:00~18:00에 운영하며, 낮 12시(정오) 이전 접수 건은 당일 방문, 이후 접수 건은 익일 방문합니다."),
    ("토너·소모품은 어떻게 받나요?",
     "정품 토너·잉크·드럼 등 소모품은 렌탈료에 포함되어 무상으로 지원합니다(용지 제외). 기본은 택배로 발송하고, 급한 경우 직접 방문해 전달합니다."),
    ("단기 렌탈이나 약정 만료 후 교체도 되나요?",
     "복합기 단기 렌탈은 최소 6개월부터 가능하며 설치비·출장비·회수비가 무료입니다. 약정 만료 교체 고객은 기존 장비 철수와 새 장비 설치 일정을 맞춰 끊김 없이 교체할 수 있습니다."),
    ("보증금이 있나요?",
     "보증금은 없습니다(0원 · 무보증). 마이프린터는 렌탈 계약 시 보증금을 받지 않아 초기 부담 없이 시작할 수 있으며, 설치비·출장비·회수비도 무료입니다."),
    ("평택에서 PC나 노트북도 같이 렌탈할 수 있나요?",
     "네. 사무용 PC 가성비(2년 34,000원·3년 29,000원), PC 고급(2년 54,000원·3년 49,000원, 모니터 추가 +10,000원), 15인치 노트북 가성비(2년 40,000원·3년 35,000원), 경량 노트북 고급(2년 60,000원·3년 55,000원)을 복합기와 함께 렌탈합니다. 최소 약정은 2년이고 3년 약정 시 월 5,000원 할인되며, 모든 금액은 VAT 별도입니다."),
]

# 사이트 페이지 정의
PAGES = {
    "home": {
        "path": "/", "file": "index.html", "nav": "홈", "crumb": "평택복합기렌탈",
        "title": "평택 복합기 렌탈 · 복사기 임대 | 평택복합기렌탈 마이프린터",
        "ogtitle": "평택복합기렌탈 - 평택 복사기 임대 · 프린터 대여",
        "desc": "평택 복합기 렌탈·평택복합기렌탈·복사기 임대·프린터 대여. 고덕신도시·평택역·소사벌·송탄·포승 전역 방문 설치, 보증금 0원, 토너·소모품 무상, 업력 14년 차·전담 엔지니어 5명. 캐논 흑백 소형 월 20,000원~, 엡손 L6191 A4 컬러 무한잉크 월 25,000원~. 평일 09:00~18:00, 낮 12시 이전 접수 당일 방문.",
        "keywords": "평택 복합기 렌탈, 평택복합기렌탈, 평택 복사기 임대, 평택 프린터 대여, 평택 플로터 판매·렌탈, 평택 A3 컬러 복합기, 고덕 복합기 렌탈, 평택역 복사기 임대, 소사벌 프린터 대여, 송탄 복합기 렌탈, 포승 프린터 대여, 평택 사무용 복합기 렌탈, 마이프린터 평택",
    },
    "area": {
        "path": "/area/", "file": "area/index.html", "nav": "설치 현황", "crumb": "설치 현황",
        "title": "설치 현황 | 평택 복합기 렌탈 마이프린터",
        "ogtitle": "설치 현황 | 평택 복합기 렌탈 마이프린터",
        "desc": "평택 복합기 렌탈 설치 현황과 권역별 안내. 고덕신도시, 비전·소사벌, 평택역·통복, 송탄·서정, 세교·죽백, 포승·청북, 안중·진위까지 평택 전 지역 방문 설치. 권역별 추천 기종과 설치 전 확인 사항을 정리했습니다.",
        "keywords": "평택 복합기 렌탈 설치 현황, 평택복합기렌탈, 고덕신도시 복합기 렌탈, 고덕 복사기 임대, 비전동 복합기 렌탈, 소사벌 프린터 대여, 평택역 복사기 임대, 통복동 복합기, 송탄 복합기 렌탈, 서정리 프린터 렌탈, 세교동 복합기, 죽백동 프린터, 포승 프린터 대여, 포승 물류센터 복합기, 청북 복합기 렌탈, 안중 프린터 렌탈, 진위면 복사기 임대, 평택 설치 권역",
    },
    "pricing": {
        "path": "/pricing/", "file": "pricing/index.html", "nav": "렌탈 요금", "crumb": "렌탈 요금 · 기종 안내",
        "title": "렌탈 요금 · 기종 안내 | 평택 복합기 렌탈 마이프린터",
        "ogtitle": "렌탈 요금 · 기종 안내 | 평택 복합기 렌탈 마이프린터",
        "desc": "평택 복합기 렌탈 추천 기종 10종 월 렌탈료 전체 안내. 캐논 흑백 소형 월 20,000원~, 엡손 L6191 A4 컬러 무한잉크 월 25,000원~, HP 오피스젯 8710, 캐논 GX7192, 교세라 5526, 캐논 MF237, 신도리코 D321, 캐논 iR C3222·C3226, HP 디자인젯 T250 플로터, PC·노트북 4종. 3년 약정 기본·2년 +2만 원·보증금 0원·VAT 별도.",
        "keywords": "평택 복합기 렌탈 요금, 평택복합기렌탈, 평택 복사기 렌탈비, 평택 프린터 렌탈 가격, 평택 복합기 월 렌탈료, 캐논 흑백 레이저 소형 프린터 20000원, HP 오피스젯 8710 렌탈, 캐논 GX7192 렌탈, 교세라 5526 렌탈, 캐논 MF237 렌탈, 신도리코 D321 렌탈, 캐논 iR C3222 렌탈, 캐논 iR C3226 렌탈, HP 디자인젯 T250 플로터 렌탈, 평택 PC 노트북 렌탈, 평택 A3 복합기 렌탈, 평택 플로터 렌탈",
    },
    "about": {
        "path": "/about/", "file": "about/index.html", "nav": "회사소개", "crumb": "회사소개 · A/S 기준",
        "title": "회사소개 · A/S 기준 | 평택 복합기 렌탈 마이프린터",
        "ogtitle": "회사소개 · A/S 기준 | 평택 복합기 렌탈 마이프린터",
        "desc": "마이프린터 평택복합기렌탈 회사소개와 A/S 기준. 업력 14년 차·전담 엔지니어 5명, 평일 09:00~18:00 낮 12시 이전 접수 당일 방문·이후 익일 방문, 토너·소모품 무상, 대체기 지원, 단기 렌탈 6개월부터, 보증금 0원.",
        "keywords": "마이프린터 평택, 평택복합기렌탈 회사소개, 평택 복합기 렌탈 업체, 평택 복사기 임대 A/S, 마이프린터 A/S 기준, 평택 복합기 방문 수리, 평택 프린터 토너 무상, 복합기 단기 렌탈 6개월, 평택 복합기 보증금 0원, 업력 14년 차 전담 엔지니어 5명, 평택 복합기 렌탈 전국 지점 방문 수리",
    },
    "cases": {
        "path": "/cases/", "file": "cases/index.html", "nav": "설치 사례", "crumb": "설치 사례",
        "title": "설치 사례 | 평택 복합기 렌탈 마이프린터",
        "ogtitle": "설치 사례 | 평택 복합기 렌탈 마이프린터",
        "desc": "평택 복합기 렌탈 최근 설치 사례. 평택 디자인사무실·평택 사무실 복합기렌탈 설치 후기와 마이프린터 본사 포토후기 링크를 확인하세요. 고덕·평택역·소사벌·송탄·포승 현장 설치 상담 010-2966-9719.",
        "keywords": "평택 복합기 렌탈 설치 사례, 평택복합기렌탈 후기, 평택 복사기 설치 후기, 평택 디자인사무실 복합기렌탈, 평택 사무실 복합기렌탈, 평택 프린터 렌탈 포토후기, 마이프린터 평택 설치 현장, 고덕 복합기 설치, 평택역 복사기 설치, 포승 복합기 설치, 송탄 프린터 렌탈 후기",
    },
    "faq": {
        "path": "/faq/", "file": "faq/index.html", "nav": "자주 묻는 질문", "crumb": "자주 묻는 질문 (FAQ)",
        "title": "자주 묻는 질문 (FAQ) | 평택 복합기 렌탈 마이프린터",
        "ogtitle": "자주 묻는 질문 (FAQ) | 평택 복합기 렌탈 마이프린터",
        "desc": "평택 복합기 렌탈 자주 묻는 질문. 고덕신도시·소사벌 설치 여부, 포승 물류센터 A/S, 흑백 다량 출력, 플로터·어린이집 추천, VAT 별도 여부, A/S 방문 시간, 토너·소모품, 단기 렌탈·보증금 0원, PC·노트북 렌탈까지 13문항 답변.",
        "keywords": "평택 복합기 렌탈 자주 묻는 질문, 평택복합기렌탈 FAQ, 평택 복사기 임대 Q&A, 고덕신도시 복합기 설치, 포승 물류센터 복합기 A/S, 평택 복합기 렌탈 VAT, 평택 복합기 A/S 방문 시간, 평택 복합기 보증금, 평택 복합기 단기 렌탈, 평택 프린터 렌탈 토너, 평택 PC 노트북 렌탈",
    },
}

NAV_ORDER = ["home", "area", "pricing", "about", "cases", "faq"]

RELATED = {
    "area": ["pricing", "about", "faq"],
    "pricing": ["area", "about", "faq", "cases"],
    "about": ["pricing", "area", "faq", "cases"],
    "cases": ["area", "pricing", "about"],
    "faq": ["pricing", "about", "area", "cases"],
}
RELATED_LABEL = {
    "home": "평택 복합기 렌탈 홈",
    "area": "설치 현황 · 권역별 안내",
    "pricing": "렌탈 요금 · 기종 안내",
    "about": "회사소개 · A/S 기준",
    "cases": "설치 사례",
    "faq": "자주 묻는 질문 (FAQ)",
}

# --------------------------------------------------------------------------- 공통 조각


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def url_of(key):
    return DOMAIN + PAGES[key]["path"]


def topbar():
    return """<div class="topbar">
  <div class="wrap">
    <span class="hours">평일 09:00 ~ 18:00 <span class="dot">·</span> 점심 12:00 ~ 13:00 <span class="dot">·</span> 토·일·공휴일 휴무</span>
    <span><a href="tel:01029669719">010-2966-9719</a> 전화 상담</span>
  </div>
</div>"""


def header(active):
    links = []
    for k in NAV_ORDER:
        cur = ' aria-current="page"' if k == active else ""
        links.append(f'      <a href="{PAGES[k]["path"]}"{cur}>{PAGES[k]["nav"]}</a>')
    nav = "\n".join(links)
    return f"""<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/">
      <img src="/assets/logo.jpg" alt="마이프린터 로고" width="208" height="114">
      <span class="badge">평택복합기렌탈</span>
    </a>
    <nav class="nav" aria-label="주요 메뉴">
{nav}
    </nav>
    <a class="header-cta" href="tel:01029669719">010-2966-9719</a>
  </div>
</header>"""


def crumbs(key):
    pg = PAGES[key]
    path = pg["path"]
    if key == "home":
        items = [
            f'        <li><a href="https://hprinter.co.kr/">마이프린터</a></li>',
            f'        <li aria-current="page">평택복합기렌탈</li>',
        ]
    else:
        items = [
            f'        <li><a href="https://hprinter.co.kr/">마이프린터</a></li>',
            f'        <li><a href="/">평택복합기렌탈</a></li>',
            f'        <li aria-current="page">{esc(pg["crumb"])}</li>',
        ]
    body = "\n".join(items)
    return f"""<nav class="crumbs" aria-label="현재 위치">
  <div class="wrap">
    <ol>
{body}
    </ol>
  </div>
</nav>"""


def footer(active):
    flinks = []
    for k in NAV_ORDER:
        cur = ' aria-current="page"' if k == active else ""
        flinks.append(f'      <a href="{PAGES[k]["path"]}"{cur}>{RELATED_LABEL[k]}</a>')
    fnav = "\n".join(flinks)
    return f"""<footer class="site-footer">
  <div class="wrap">
    <nav class="fnav" aria-label="사이트 메뉴">
{fnav}
    </nav>
    <div class="cols">
      <div>
        <div class="brandline">
          <img src="/assets/logo.jpg" alt="마이프린터" width="208" height="114">
          <strong>평택 복합기 렌탈 · 복사기 임대 · 프린터 대여</strong>
        </div>
        <p>마이프린터는 전국 렌탈과 전국 지점 방문 수리를 제공합니다(평일 09:00~18:00). 고덕·평택역·소사벌·송탄·포승 사무실·학원·병원·어린이집·공단 현장까지 상담받으실 수 있습니다.</p>
        <div class="biz">
          회사명 마이프린터 · 대표 이지훈 · 대표전화 010-2966-9719<br>
          상담·방문 수리 평일 09:00~18:00 (전국 지점 방문 수리)<br>
          주소 경기도 수원시 권선구 세류동 460-20<br>
          사업자등록번호 135-24-94547 · 통신판매업 신고 제2014-수원권선-0342호<br>
          개인정보관리책임자 이지훈 (hprinter@naver.com)
        </div>
        <p class="copy">COPYRIGHT © 2012 복합기렌탈 마이프린터. ALL RIGHTS RESERVED.</p>
      </div>
      <div>
        <ul>
          <li><a href="https://hprinter.co.kr/" target="_blank" rel="noopener">마이프린터 본사 사이트</a></li>
          <li><a href="https://hprinter.co.kr/category/%EB%A0%8C%ED%83%88%EC%83%81%ED%92%88/159/" target="_blank" rel="noopener">렌탈상품 전체 기종</a></li>
          <li><a href="https://pf.kakao.com/_JBNxaj/chat" target="_blank" rel="noopener">카카오톡 견적요청</a></li>
          <li><a href="https://hprinter.co.kr/category/%ED%8F%89%ED%83%9D%EB%B3%B5%ED%95%A9%EA%B8%B0%EB%A0%8C%ED%83%88/299/" target="_blank" rel="noopener">평택 지역 상세 안내 (본사 사이트)</a></li>
          <li><a href="https://guide.hprinter.co.kr/" target="_blank" rel="noopener">마이프린터 복합기·플로터 렌탈 가이드</a></li>
          <li><a href="tel:01029669719">전화 상담 010-2966-9719</a></li>
        </ul>
      </div>
    </div>
  </div>
</footer>
<div class="callbar">
  <a class="c1" href="tel:01029669719">전화 상담</a>
  <a class="c2" href="https://pf.kakao.com/_JBNxaj/chat" target="_blank" rel="noopener">카카오톡 견적</a>
</div>"""


def cta(title, text):
    return f"""<section class="cta">
  <div class="wrap">
    <div>
      <h2>{title}</h2>
      <p>{text}</p>
      <a class="phone" href="tel:01029669719">010-2966-9719<small>평일 09:00~18:00 · 점심 12:00~13:00 · 토·일·공휴일 휴무</small></a>
    </div>
    <div class="cta-actions">
      <a class="btn btn-primary" href="tel:01029669719">전화 상담하기</a>
      <a class="btn btn-outline" href="https://pf.kakao.com/_JBNxaj/chat" target="_blank" rel="noopener">카카오톡 견적요청</a>
    </div>
  </div>
</section>"""


def related(key):
    keys = RELATED.get(key, [])
    if not keys:
        return ""
    lis = "\n".join(
        f'      <li><a href="{PAGES[k]["path"]}">{RELATED_LABEL[k]}</a></li>' for k in keys
    )
    return f"""    <div class="related">
      <h2>함께 보면 좋은 안내</h2>
      <ul>
{lis}
      </ul>
    </div>"""


def page_hero(eyebrow, h1, lead, note=None):
    note_html = f'\n      <p class="hero-note">{note}</p>' if note else ""
    return f"""<section class="page-hero">
  <div class="wrap">
    <div>
      <span class="eyebrow">{eyebrow}</span>
      <h1>{h1}</h1>
      <p>{lead}</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="tel:01029669719">전화로 견적 문의</a>
        <a class="btn btn-outline" href="https://pf.kakao.com/_JBNxaj/chat" target="_blank" rel="noopener">카카오톡 견적요청</a>
      </div>{note_html}
    </div>
  </div>
</section>"""


def section_head(eyebrow, h2, p):
    return f"""    <div class="section-head">
      <span class="eyebrow">{eyebrow}</span>
      <h2>{h2}</h2>
      <p>{p}</p>
    </div>"""


def stats_block():
    return """<div class="stats">
    <div class="stat"><b>25,000원</b><span>컬러 입문 월 렌탈료</span><small>엡손 L6191 A4 컬러 무한잉크 복합기 기준 · VAT 별도</small></div>
    <div class="stat"><b>0원</b><span>설치비·A/S 출장비</span><small>용지값만 별도</small></div>
    <div class="stat"><b>전국 렌탈</b><span>전국 지점 방문 수리</span><small>평일 09:00~18:00 · 낮 12시 이전 접수 당일 방문</small></div>
    <div class="stat"><b>3년</b><span>기본 약정 기간</span><small>2년·팩스 옵션 선택 가능</small></div>
    </div>"""


def model_cards():
    out = []
    for name, chip, price, _num, basic, feats, use in MODELS:
        lis = "\n".join(f"        <li>{f}</li>" for f in feats)
        out.append(f"""    <article class="model">
      <span class="chip">{chip}</span>
      <h3>{name}</h3>
      <div class="price"><b>{price}</b><span>/ 월 · VAT 별도</span></div>
      <p class="basic">기본매수 · {basic}</p>
      <ul>
{lis}
      </ul>
      <p class="use">{use}</p>
    </article>""")
    return "\n".join(out)


def pc_cards():
    out = []
    for name, p3, p2, feats, use in PCS:
        lis = "\n".join(f"        <li>{f}</li>" for f in feats)
        out.append(f"""    <article class="model">
      <span class="chip">PC·노트북 · 최소 2년 약정</span>
      <h3>{name}</h3>
      <div class="price"><b>{p3}</b><span>/ 월 · 3년 약정 (2년 {p2})</span></div>
      <p class="basic">최소 2년 약정 · VAT 별도</p>
      <ul>
{lis}
      </ul>
      <p class="use">{use}</p>
    </article>""")
    return "\n".join(out)


def faq_details(items):
    out = []
    for q, a in items:
        out.append(f"""    <details>
      <summary><span class="q">Q</span><span>{esc(q)}</span><span class="chev">▾</span></summary>
      <div class="a">{esc(a)}</div>
    </details>""")
    return "\n".join(out)


def cases_block(items):
    out = []
    for title, date, desc, link in items:
        out.append(f"""    <article class="case">
      <span class="date">{date}</span>
      <div>
        <h3>{title}</h3>
        <p>{desc}</p>
        <a href="{link}" target="_blank" rel="noopener">설치 후기 보기</a>
      </div>
    </article>""")
    return "\n".join(out)


# --------------------------------------------------------------------------- JSON-LD


def offers_graph():
    offers = []
    for name, _chip, _p, price_num, basic, _feats, _use in MODELS:
        offers.append({
            "@type": "Offer",
            "name": f"{name} 월 렌탈 (기본매수 {basic}, VAT 별도)",
            "itemOffered": {"@type": "Product", "name": name},
            "price": price_num,
            "priceCurrency": "KRW",
            "priceSpecification": {
                "@type": "UnitPriceSpecification",
                "price": price_num,
                "priceCurrency": "KRW",
                "valueAddedTaxIncluded": False,
                "unitText": "월",
            },
        })
    return offers


def jsonld_main():
    url = DOMAIN + "/"
    pg = PAGES["home"]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "LocalBusiness",
                "@id": url + "#business",
                "name": "마이프린터 평택복합기렌탈",
                "description": pg["desc"],
                "url": url,
                "telephone": "+82-10-2966-9719",
                "image": {"@type": "ImageObject", "url": url + "assets/logo.jpg", "width": 208, "height": 114},
                "logo": {"@type": "ImageObject", "url": url + "assets/logo.jpg", "width": 208, "height": 114},
                "priceRange": "월 20,000원 ~ 100,000원 (VAT 별도)",
                "taxID": "135-24-94547",
                "alternateName": ["마이프린터", "hprinter", "마이 프린터"],
                "sameAs": [
                    "https://www.hprinter.co.kr/",
                    "https://hprinter.tistory.com/",
                    "https://guide.hprinter.co.kr/",
                    "https://place.map.kakao.com/227769123",
                    "https://pf.kakao.com/_JBNxaj/chat",
                ],
                "knowsAbout": [
                    "복합기 렌탈", "복사기 임대", "프린터 렌탈", "플로터 렌탈",
                    "A3 컬러 복합기", "사무용 컴퓨터 렌탈", "방문 유지보수", "토너 무상 지원",
                ],
                "currenciesAccepted": "KRW",
                "makesOffer": offers_graph(),
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "세류동 460-20",
                    "addressLocality": "수원시 권선구",
                    "addressRegion": "경기도",
                    "addressCountry": "KR",
                },
                "areaServed": {"@type": "AdministrativeArea", "name": "평택시"},
                "openingHoursSpecification": [{
                    "@type": "OpeningHoursSpecification",
                    "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                    "opens": "09:00", "closes": "18:00",
                    "description": "상담·방문 수리 시간 (평일 09:00~18:00, 낮 12시 이전 접수 건 당일 방문·낮 12시 이후 접수 건 익일 방문, 전국 지점 방문 수리)",
                }],
                "parentOrganization": {
                    "@type": "Organization",
                    "name": "마이프린터",
                    "url": "https://hprinter.co.kr/",
                    "taxID": "135-24-94547",
                    "alternateName": ["마이프린터", "hprinter", "마이 프린터"],
                    "sameAs": [
                        "https://www.hprinter.co.kr/",
                        "https://hprinter.tistory.com/",
                        "https://guide.hprinter.co.kr/",
                        "https://place.map.kakao.com/227769123",
                        "https://pf.kakao.com/_JBNxaj/chat",
                    ],
                    "knowsAbout": [
                        "복합기 렌탈", "복사기 임대", "프린터 렌탈", "플로터 렌탈",
                        "A3 컬러 복합기", "사무용 컴퓨터 렌탈", "방문 유지보수", "토너 무상 지원",
                    ],
                },
                "hasOfferCatalog": {
                    "@type": "OfferCatalog",
                    "name": "평택 복합기 렌탈 기종별 월 렌탈료",
                    "itemListElement": [
                        {"@type": "Offer", "itemOffered": {"@type": "Product", "name": name},
                         "price": price_num, "priceCurrency": "KRW"}
                        for name, _chip, _p, price_num, _basic, _f, _u in MODELS
                    ] + [
                        {"@type": "Offer", "itemOffered": {"@type": "Product", "name": f"{n} (PC·노트북)"},
                         "price": int(p3.replace("원", "").replace(",", "")), "priceCurrency": "KRW"}
                        for n, p3, _p2, _f, _u in PCS
                    ],
                },
            },
            {
                "@type": "BreadcrumbList",
                "@id": url + "#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "마이프린터", "item": "https://hprinter.co.kr/"},
                    {"@type": "ListItem", "position": 2, "name": "평택복합기렌탈", "item": url},
                ],
            },
            {
                "@type": "WebSite",
                "@id": url + "#website",
                "name": "평택복합기렌탈",
                "alternateName": "평택 복합기 렌탈",
                "url": url,
                "inLanguage": "ko-KR",
                "publisher": {"@type": "Organization", "name": "마이프린터", "url": "https://hprinter.co.kr/"},
            },
            {
                "@type": "WebPage",
                "@id": url + "#webpage",
                "url": url,
                "name": pg["title"],
                "description": pg["desc"],
                "inLanguage": "ko-KR",
                "isPartOf": {"@id": url + "#website"},
                "about": {"@id": url + "#business"},
                "breadcrumb": {"@id": url + "#breadcrumb"},
                "primaryImageOfPage": {
                    "@type": "ImageObject", "url": url + "assets/logo.jpg", "width": 208, "height": 114,
                },
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2)


def jsonld_sub(key):
    url = url_of(key)
    pg = PAGES[key]
    crumbs_items = [
        {"@type": "ListItem", "position": 1, "name": "마이프린터", "item": "https://hprinter.co.kr/"},
        {"@type": "ListItem", "position": 2, "name": "평택복합기렌탈", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 3, "name": pg["crumb"], "item": url},
    ]
    graph = [
        {
            "@type": "BreadcrumbList",
            "@id": url + "#breadcrumb",
            "itemListElement": crumbs_items,
        },
        {
            "@type": "WebPage",
            "@id": url + "#webpage",
            "url": url,
            "name": pg["title"],
            "description": pg["desc"],
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": DOMAIN + "/#website"},
            "about": {"@id": DOMAIN + "/#business"},
            "breadcrumb": {"@id": url + "#breadcrumb"},
            "primaryImageOfPage": {
                "@type": "ImageObject", "url": DOMAIN + "/assets/logo.jpg", "width": 208, "height": 114,
            },
        },
    ]
    if key == "faq":
        graph.append({
            "@type": "FAQPage",
            "@id": url + "#faq",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in FAQ
            ],
        })
    if key == "pricing":
        items = []
        pos = 1
        for name, chip, _p, price_num, basic, _feats, _use in MODELS:
            items.append({
                "@type": "ListItem",
                "position": pos,
                "name": f"{name} ({chip})",
                "item": {
                    "@type": "Offer",
                    "name": f"{name} 월 렌탈 (기본매수 {basic}, VAT 별도)",
                    "price": price_num,
                    "priceCurrency": "KRW",
                    "priceSpecification": {
                        "@type": "UnitPriceSpecification",
                        "price": price_num,
                        "priceCurrency": "KRW",
                        "valueAddedTaxIncluded": False,
                        "unitText": "월",
                    },
                    "itemOffered": {"@type": "Product", "name": name},
                },
            })
            pos += 1
        for name, p3, p2, _feats, _use in PCS:
            items.append({
                "@type": "ListItem",
                "position": pos,
                "name": f"{name} (PC·노트북)",
                "item": {
                    "@type": "Offer",
                    "name": f"{name} 월 렌탈 (3년 약정 {p3}, 2년 약정 {p2}, 최소 2년 약정, VAT 별도)",
                    "price": int(p3.replace("원", "").replace(",", "")),
                    "priceCurrency": "KRW",
                    "priceSpecification": {
                        "@type": "UnitPriceSpecification",
                        "price": int(p3.replace("원", "").replace(",", "")),
                        "priceCurrency": "KRW",
                        "valueAddedTaxIncluded": False,
                        "unitText": "월",
                    },
                    "itemOffered": {"@type": "Product", "name": name},
                },
            })
            pos += 1
        graph.append({
            "@type": "ItemList",
            "@id": url + "#offers",
            "name": "평택 복합기 렌탈 추천 기종 월 렌탈료 (10종) · PC·노트북 4종",
            "numberOfItems": len(items),
            "itemListElement": items,
        })
    if key == "about":
        graph.append({
            "@type": "Organization",
            "@id": DOMAIN + "/#organization",
            "name": "마이프린터",
            "url": "https://hprinter.co.kr/",
            "telephone": "+82-10-2966-9719",
            "email": "hprinter@naver.com",
            "taxID": "135-24-94547",
            "foundingDate": "2016",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "세류동 460-20",
                "addressLocality": "수원시 권선구",
                "addressRegion": "경기도",
                "addressCountry": "KR",
            },
            "areaServed": {"@type": "AdministrativeArea", "name": "평택시"},
            "description": "업력 14년 차 복합기 렌탈 업체 마이프린터 · 전담 엔지니어 5명 보유 · 평택시 전역 방문 설치 및 전국 지점 방문 수리",
            "parentOrganization": {"@type": "Organization", "name": "마이프린터", "url": "https://hprinter.co.kr/"},
            "sameAs": [
                "https://www.hprinter.co.kr/",
                "https://hprinter.tistory.com/",
                "https://guide.hprinter.co.kr/",
                "https://place.map.kakao.com/227769123",
                "https://pf.kakao.com/_JBNxaj/chat",
            ],
        })
    if key == "area":
        graph.append({
            "@type": "Service",
            "@id": url + "#service",
            "name": "평택 복합기 렌탈 · 복사기 임대 · 프린터 대여",
            "serviceType": "복합기 렌탈",
            "provider": {"@id": DOMAIN + "/#business"},
            "areaServed": [{"@type": "Place", "name": d[0]} for d in DONGS],
            "url": url,
        })
    if key == "cases":
        graph.append({
            "@type": "ItemList",
            "@id": url + "#cases",
            "name": "평택 복합기 렌탈 최근 설치 사례",
            "numberOfItems": len(CASES),
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "name": c[0],
                    "url": c[3],
                }
                for i, c in enumerate(CASES)
            ],
        })
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------- <head>


def head(key):
    pg = PAGES[key]
    url = url_of(key)
    ld = jsonld_main() if key == "home" else jsonld_sub(key)
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pg["title"]}</title>
<meta name="description" content="{pg["desc"]}">
<meta name="keywords" content="{pg["keywords"]}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="naver-site-verification" content="{NAVER_VERIFY}" />
<meta name="msvalidate.01" content="{MSVALIDATE}" />
<link rel="canonical" href="{url}">
<meta name="author" content="마이프린터">
<meta property="og:type" content="website">
<meta property="og:site_name" content="평택 복합기 렌탈">
<meta property="og:title" content="{pg["ogtitle"]}">
<meta property="og:description" content="{pg["desc"]}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{pg["ogtitle"]}">
<meta name="twitter:description" content="{pg["desc"]}">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png">
<link rel="icon" type="image/png" sizes="96x96" href="/assets/favicon-96.png">
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css">
<link rel="stylesheet" href="/assets/multipage.css">
<script type="application/ld+json">
{ld}
</script>
{GA4_SNIPPET}</head>"""


def wrap_page(key, main_html):
    return f"""{head(key)}
<body>
<a class="skip" href="#main">본문 바로가기</a>

{topbar()}
{header(key)}
{crumbs(key)}

<main id="main">
{main_html}
</main>

{footer(key)}
</body>
</html>
"""


# --------------------------------------------------------------------------- 페이지별 본문


def page_home():
    price_rows = [
        ("소량 입문 · 흑백 레이저", "캐논 흑백 레이저 소형 프린터", "월 100매", "20,000원"),
        ("소량 입문 · A4 컬러 무한잉크", "엡손 L6191 A4 컬러 무한잉크 복합기", "월 100매", "25,000원"),
        ("A4 컬러 무한잉크", "HP 오피스젯 8710", "500매", "30,000원"),
        ("A4 컬러 무한잉크", "캐논 GX7192", "500매", "35,000원"),
        ("A4 컬러 레이저", "교세라 5526", "흑백 100 · 컬러 100", "40,000원"),
        ("A4 흑백 레이저", "캐논 MF237", "흑백 500매", "40,000원"),
        ("A3 컬러 레이저 신품", "신도리코 D321", "흑백 1,000 · 컬러 100", "50,000원"),
        ("A1·A2 플로터", "HP 디자인젯 T250", "500매", "60,000원"),
    ]
    rows = "\n".join(
        f'      <tr><td data-label="구분">{a}</td><td data-label="대표 기종">{b}</td>'
        f'<td data-label="기본매수">{c}</td><td data-label="월 렌탈료 (VAT 별도)">{d}</td></tr>'
        for a, b, c, d in price_rows
    )
    ind_rows = "\n".join(
        f'      <tr><td data-label="업종·규모">{a}</td><td data-label="주요 출력">{b}</td>'
        f'<td data-label="추천 기종">{c}</td><td data-label="월 렌탈료">{d}</td></tr>'
        for a, b, c, d in INDUSTRIES
    )
    preview_faq_keys = [0, 1, 2, 3, 11]
    pfaq = faq_details([FAQ[i] for i in preview_faq_keys])

    return f"""<section class="hero">
  <div class="wrap">
    <div>
      <span class="eyebrow">평택 복합기 렌탈 · 평택복합기렌탈 · 복사기 임대 · 프린터 대여 · 플로터 판매·렌탈</span>
      <h1>평택 복합기 렌탈 · 복사기 임대<br>평택복합기렌탈 · 프린터 대여</h1>
      <p class="hero-line">고덕신도시 오피스의 계약서와 안내물, 포승·평택항 물류센터의 운송서류, 송탄·평택역 상권의 소규모 사무실, 건설·설계 사무실의 A1 도면 — 평택은 신도시와 산업단지가 한 시에 있습니다.</p>
      <ul>
      <li>고덕신도시·평택역·소사벌·송탄·포승 전역 방문 설치</li>
      <li>설치비·방문 A/S 출장비 0원</li>
      <li>토너·잉크·드럼 무상 (용지 제외)</li>
      <li>업력 14년 차 · 전담 엔지니어 5명 보유 (1~2인 소규모 업체 대비 빠르고 안정적인 방문 A/S)</li>
      <li>보증금 0원(무보증) · 설치비·출장비·회수비 무료</li>
      <li>캐논 흑백 레이저 소형 프린터 월 20,000원~ (기본매수 월 100매 · 3년 약정)</li>
      <li>엡손 L6191 A4 컬러 무한잉크 복합기 월 25,000원~ (기본매수 월 100매 · 5년 약정)</li>
      <li>낮 12시 이전 A/S 접수 시 당일 방문 · 토너 기본 택배 발송 · 단기 렌탈 6개월부터(설치·출장·회수비 무료)</li>
      <li>A4·A3 컬러 복합기, 프린터 대여, 플로터 판매·렌탈, 사무용 PC·노트북 4종 동시 렌탈</li>
      </ul>
      <div class="hero-actions">
        <a class="btn btn-primary" href="tel:01029669719">전화로 견적 문의</a>
        <a class="btn btn-outline" href="https://pf.kakao.com/_JBNxaj/chat" target="_blank" rel="noopener">카카오톡 견적요청</a>
      </div>
      <p class="hero-note">고덕·평택역·소사벌·송탄·포승 전역 방문 설치 · 전국 렌탈 · 전국 지점 방문 수리 · 상담 010-2966-9719 · 평일 09:00~18:00</p>
    </div>
    <aside class="price-card" aria-label="기종별 월 렌탈료 요약">
      <div class="pc-head">
        <strong>기종별 월 렌탈료</strong>
        <span>3년 약정 기준 · 엡손 L6191 5년 약정 · VAT 별도</span>
      </div>
      <div class="pc-row"><span>캐논 흑백 레이저 소형 프린터</span><b>월 <em>20,000</em>원~</b></div>
      <div class="pc-row"><span>엡손 L6191 A4 컬러 무한잉크 복합기</span><b>월 <em>25,000</em>원~</b></div>
      <div class="pc-row"><span>A4 컬러·흑백 레이저 복합기</span><b>월 <em>40,000</em>원~</b></div>
      <div class="pc-row"><span>A3 컬러 레이저 복합기</span><b>월 <em>50,000</em>원~</b></div>
      <div class="pc-row"><span>A1·A0 대형 플로터</span><b>월 <em>60,000</em>원~</b></div>
      <p class="pc-foot">표시 금액은 렌탈상품 목록 기준 시작가이며 부가세(VAT) 별도입니다. 보증금은 없습니다(0원 · 무보증). 기본매수·약정기간·옵션에 따라 달라집니다.</p>
    </aside>
  </div>
</section>

<section class="tight">
  <div class="wrap">
    {stats_block()}
  </div>
</section>

<section class="bg-white" id="guide">
  <div class="wrap">
{section_head("사이트 안내", "평택 복합기 렌탈, 무엇이 궁금하신가요?", "설치 권역, 기종과 요금, A/S 기준, 실제 설치 사례, 자주 묻는 질문을 페이지별로 정리했습니다.")}
    <div class="hubs">
      <a class="hub" href="/area/">
        <span class="k">01 · 설치 현황</span>
        <strong>평택 설치 권역 안내</strong>
        <span class="d">고덕신도시·비전·소사벌·평택역·송탄·포승·안중 7개 권역별 추천 기종과 설치 전 확인 사항.</span>
        <span class="more">설치 현황 보기 →</span>
      </a>
      <a class="hub" href="/pricing/">
        <span class="k">02 · 렌탈 요금</span>
        <strong>추천 기종 · 월 렌탈료 전체</strong>
        <span class="d">캐논 흑백 소형 월 20,000원~, 엡손 L6191 컬러 무한잉크 월 25,000원~, A4·A3 복합기 10종과 PC·노트북 4종의 월 렌탈료 전체 안내.</span>
        <span class="more">렌탈 요금 보기 →</span>
      </a>
      <a class="hub" href="/about/">
        <span class="k">03 · 회사소개</span>
        <strong>마이프린터 · A/S 기준</strong>
        <span class="d">업력 14년 차·전담 엔지니어 5명. 낮 12시 이전 접수 당일 방문, 토너 무상, 대체기, 단기 렌탈 6개월, 보증금 0원.</span>
        <span class="more">회사소개 · A/S 기준 보기 →</span>
      </a>
      <a class="hub" href="/cases/">
        <span class="k">04 · 설치 사례</span>
        <strong>평택 최근 설치 현장</strong>
        <span class="d">평택 디자인사무실·평택 사무실 등 실제 설치 사례와 마이프린터 본사 포토후기 모음.</span>
        <span class="more">설치 사례 보기 →</span>
      </a>
      <a class="hub" href="/faq/">
        <span class="k">05 · FAQ</span>
        <strong>자주 묻는 질문</strong>
        <span class="d">설치 지역, 포승 물류센터 A/S, 흑백 다량 출력, 플로터, VAT, 보증금, PC·노트북까지 13문항.</span>
        <span class="more">자주 묻는 질문 보기 →</span>
      </a>
    </div>
  </div>
</section>

<section id="about">
  <div class="wrap">
{section_head("평택 복합기렌탈 지역 안내", "평택 복합기렌탈, 사무실은 무엇을 뽑는지부터 다릅니다", "같은 평택시이라도 권역과 업종에 따라 필요한 기종이 갈립니다. 상담에서 확인하는 순서를 정리했습니다.")}
    <div class="intro-grid">
      <div><h3>평택은 고덕신도시와 산업단지가 함께 있습니다.</h3><p>고덕국제화계획지구와 세교·소사벌 일대의 신축 오피스는 계약서와 안내물을 컬러로 자주 뽑고, 스캔한 서류를 공유 폴더로 보내는 일이 많습니다. 반대로 포승·청북·안중의 산업단지와 물류센터는 거래명세서와 운송서류를 하루에 수백 장씩 흑백으로 뽑습니다.</p></div>
      <div><h3>포승·평택항 현장은 환경이 다릅니다.</h3><p>물류센터와 공장 사무실은 먼지가 많고 전원·네트워크 환경이 사무실과 같지 않은 곳도 있습니다. 이런 현장에는 흑백 레이저 복합기가 안정적이고, 매수 초과를 대비해 기본매수 흑백 500매 이상인 기종을 권합니다.</p></div>
      <div><h3>송탄·평택역 주변과 건설·설계 사무실입니다.</h3><p>송탄·서정리·평택역 주변은 소규모 사무실과 매장이 중심이라 A4 복합기 한 대로 충분한 경우가 많습니다. 고덕·청북의 건설현장과 설계 사무실은 A1·A2 도면 출력이 필요해 HP 디자인젯 T250 플로터를 함께 상담합니다.</p></div>
    </div>
    <div class="intro-call">
      <strong>평택 복합기 렌탈 상담</strong>
      <a href="tel:01029669719">010-2966-9719</a>
      <span>지역·업종·월 인쇄량을 알려 주시면 기종과 월 요금을 정리해 드립니다.</span>
    </div>
  </div>
</section>

<section class="bg-white" id="industries">
  <div class="wrap">
{section_head("업종별 추천", "평택 복합기렌탈 업종별 추천 기종", "고덕·평택역·소사벌·송탄·포승에서 많이 상담하는 업종을 기준으로, 실제로 뽑는 문서와 기종을 묶었습니다. 금액은 3년 약정 시작가이며 VAT 별도입니다.")}
    <div class="table-wrap">
      <table>
        <caption class="skip">평택 업종별 복합기 추천 표</caption>
        <thead>
          <tr><th scope="col">업종 · 규모</th><th scope="col">주요 출력</th><th scope="col">추천 기종</th><th scope="col">월 렌탈료 (VAT 별도)</th></tr>
        </thead>
        <tbody>
{ind_rows}
        </tbody>
      </table>
    </div>
    <p class="table-note">표의 금액은 3년 약정 기준 시작가(VAT 별도)이며, 기본매수와 옵션에 따라 달라집니다. 기종·요금 전체 목록은 <a href="/pricing/">렌탈 요금 · 기종 안내</a>와 <a href="https://hprinter.co.kr/category/%EB%A0%8C%ED%83%88%EC%83%81%ED%92%88/159/" target="_blank" rel="noopener">마이프린터 렌탈상품</a>에서 볼 수 있습니다.</p>
  </div>
</section>

<section id="price-summary">
  <div class="wrap">
{section_head("추천 기종 · 렌탈 요금 요약", "평택 복합기렌탈 월 렌탈료 요약", "3년 약정 기준 시작가이며 부가세(VAT) 별도입니다. 기본 약정은 3년이고 2년 약정은 월 2만 원이 더해지며, 팩스 옵션은 월 1만 원입니다. 기본매수 초과 인쇄는 흑백 장당 10원·컬러 장당 100원이 기준이고, <strong>보증금은 없습니다(0원 · 무보증)</strong>.")}
    <div class="table-wrap">
      <table>
        <caption class="skip">평택 복합기 렌탈 기종별 월 렌탈료 요약</caption>
        <thead>
          <tr><th scope="col">구분</th><th scope="col">대표 기종</th><th scope="col">기본매수</th><th scope="col">월 렌탈료 (VAT 별도)</th></tr>
        </thead>
        <tbody>
{rows}
        </tbody>
      </table>
    </div>
    <p class="table-note">A3 컬러 레이저 캐논 iR C3222(월 80,000원)·캐논 iR C3226(월 90,000원)과 사무용 PC·노트북 4종(3년 29,000원~, 최소 2년 약정) 요금은 <a href="/pricing/">렌탈 요금 · 기종 안내</a>에서 확인하실 수 있습니다. 모든 기종은 보증금 0원(무보증)이며 설치비·방문 A/S 출장비가 없고 토너·잉크·드럼 등 소모품이 렌탈료에 포함됩니다(용지 제외).</p>
  </div>
</section>

<section class="bg-white" id="include">
  <div class="wrap">
{section_head("렌탈 조건 · 포함 사항", "렌탈 조건 — 렌탈료에 들어가는 것과 진행 순서", "추가로 청구되는 항목을 먼저 확인하시는 편이 좋습니다. 평택 설치도 같은 기준으로 진행됩니다.")}
    <div class="split">
      <div class="panel">
        <h3>렌탈료에 포함</h3>
        <ul>
          <li>설치비·철거비</li>
          <li>방문 A/S 출장비·부품비</li>
          <li>토너·잉크·드럼 등 소모품</li>
          <li>기기 점검·원격지원</li>
          <li>보증금 없음 (0원 · 무보증)</li>
        </ul>
        <p class="table-note">용지값만 별도이고, 월 렌탈료는 부가세(VAT) 별도입니다. 보증금은 받지 않습니다(0원 · 무보증). 초과 인쇄분은 흑백 장당 10원, 컬러 장당 100원이 기본 기준입니다.</p>
      </div>
      <div class="panel">
        <h3>진행 순서</h3>
        <div class="steps">
          <div class="step"><strong>견적 상담</strong><span>지역·업종·월 인쇄량에 맞춰 기종과 월 요금을 정리해 드립니다.</span></div>
          <div class="step"><strong>방문 설치</strong><span>설치비 없이 방문해 설치와 시운전, PC 연결을 마칩니다.</span></div>
          <div class="step"><strong>사용 · A/S</strong><span>토너·소모품은 기본 택배로 발송하고 긴급 시 직접 방문해 전달합니다. 문제가 생기면 전화·원격 확인 후 전담 엔지니어가 방문합니다(평일 09:00~18:00, 낮 12시 이전 접수 건 당일 방문·이후 접수 건 익일 방문). 수리가 오래 걸릴 경우 대체기를 지원합니다.</span></div>
        </div>
      </div>
    </div>
    <p class="table-note">A/S 방문·토너·대체기·단기 렌탈·보증금 등 전체 운영 기준은 <a href="/about/">회사소개 · A/S 기준</a>에서 확인하실 수 있습니다.</p>
  </div>
</section>

<section id="cases-preview">
  <div class="wrap">
{section_head("설치 현황 · 설치 사례", "평택 최근 설치 현장", "마이프린터가 실제로 설치한 평택 현장입니다. 사진과 현장 설명은 본사 포토후기에서 볼 수 있습니다.")}
    <div class="cases">
{cases_block(CASES)}
    </div>
    <p class="table-note">더 많은 설치 사례는 <a href="/cases/">설치 사례 페이지</a>와 <a href="https://www.hprinter.co.kr/board/gallery/list.html?board_no=8" target="_blank" rel="noopener">마이프린터 본사 포토후기</a>에서 확인하실 수 있습니다.</p>
  </div>
</section>

<section class="bg-white" id="faq-preview">
  <div class="wrap">
{section_head("자주 묻는 질문", "평택 복합기 렌탈 자주 묻는 질문", "상담에서 많이 받는 질문 다섯 가지입니다. 전체 13문항은 자주 묻는 질문 페이지에서 볼 수 있습니다.")}
    <div class="faq">
{pfaq}
    </div>
    <p class="table-note">전체 질문과 답변은 <a href="/faq/">자주 묻는 질문 (FAQ) 페이지</a>에서 확인하시고, 아래에 없는 조건은 전화로 확인하시면 바로 정리해 드립니다.</p>
  </div>
</section>

{cta("평택복합기렌탈, 조건만 알려 주시면 정리해 드립니다", "고덕·평택역·소사벌·송탄·포승 설치 상담은 전화가 가장 빠릅니다. 업종, 월 인쇄량, 필요한 기능(컬러·A3·팩스)을 알려 주세요.")}"""


def page_area():
    rows = "\n".join(
        f'      <tr><td data-label="권역·주요 업종">{a}</td><td data-label="많이 뽑는 문서">{b}</td>'
        f'<td data-label="추천 기종">{c}</td><td data-label="월 렌탈료 (VAT 별도)">{d}</td></tr>'
        for a, b, c, d in AREA_TABLE
    )
    dongs = "\n".join(
        f'      <article class="dong"><h3>{a}</h3><p>{b}</p><span class="fit">{c}</span></article>'
        for a, b, c in DONGS
    )
    return f"""{page_hero(
        "설치 현황 · 권역별 안내",
        "평택 복합기 렌탈 설치 현황<br>고덕신도시·평택역·소사벌·송탄·포승",
        "마이프린터 평택복합기렌탈은 고덕신도시부터 포승·청북 산업단지까지 평택 전 지역에 방문 설치합니다. 같은 평택시라도 권역과 업종에 따라 필요한 기종이 갈립니다. 권역별 주요 건물·업종, 많이 뽑는 문서, 추천 기종을 정리했습니다.",
        "고덕·평택역·비전·소사벌·송탄·서정리·포승·안중·청북·진위 전 지역 방문 설치 · 상담 010-2966-9719 · 평일 09:00~18:00")}

<section>
  <div class="wrap">
{section_head("권역 한눈에 보기", "평택 복합기 렌탈 권역별 추천 기종", "권역과 주요 업종에 따라 많이 뽑는 문서와 추천 기종이 다릅니다. 금액은 3년 약정 기준 시작가이며 VAT 별도입니다.")}
    <div class="table-wrap">
      <table>
        <caption class="skip">평택 권역별 복합기 렌탈 추천 표</caption>
        <thead>
          <tr><th scope="col">권역 · 주요 업종</th><th scope="col">많이 뽑는 문서</th><th scope="col">추천 기종</th><th scope="col">월 렌탈료 (VAT 별도)</th></tr>
        </thead>
        <tbody>
{rows}
        </tbody>
      </table>
    </div>
    <p class="table-note">표의 금액은 추천 기종의 3년 약정 기준 시작가(VAT 별도)이며, 기본매수와 옵션에 따라 달라집니다. 기종별 전체 요금은 <a href="/pricing/">렌탈 요금 · 기종 안내</a>에서 확인하실 수 있습니다.</p>
  </div>
</section>

<section class="bg-white" id="dongs">
  <div class="wrap">
{section_head("권역별 상세 안내", "평택 복합기렌탈 설치 현황 — 7개 권역 동별 안내", "같은 동네라도 건물 형태와 업종 구성이 다릅니다. 설치 전에 확인하는 항목과 함께 정리했습니다.")}
    <div class="dongs">
{dongs}
    </div>
  </div>
</section>

<section id="check">
  <div class="wrap">
{section_head("설치 전 확인 사항", "평택 설치 전에 확인하는 체크리스트", "방문 설치 전에 아래 항목을 알려 주시면 반입부터 설치까지 한 번에 준비합니다.")}
    <div class="split">
      <div class="panel">
        <h3>현장 확인</h3>
        <ul>
          <li>신축 단지·오피스: 반입 규정과 엘리베이터 사용 시간</li>
          <li>물류센터·공장 사무실: 먼지와 전원·네트워크 환경</li>
          <li>설치 공간과 기기 크기(스탠드형 A3 복합기·플로터 포함)</li>
          <li>방문 설치 일정과 현장 담당자 연락처</li>
        </ul>
      </div>
      <div class="panel">
        <h3>기종·요금 확인</h3>
        <ul>
          <li>한 달 인쇄량과 기본매수(월 100매·500매·흑백 1,000매 등)</li>
          <li>뽑는 문서 종류(A4·A3·A1 도면, 컬러 비중)</li>
          <li>약정 기간(3년 기본 · 2년은 월 2만 원 추가 · 팩스 월 1만 원)</li>
          <li>PC·노트북 4종 동시 렌탈 여부(최소 2년 약정)</li>
        </ul>
      </div>
    </div>
    <div class="callout" style="margin-top:22px">
      <strong>평택 전 지역 방문 설치 · 설치비·출장비·회수비 무료 · 보증금 0원(무보증)</strong>
      <ul>
        <li>설치비·방문 A/S 출장비 0원, 토너·잉크·드럼 등 소모품 무상(용지 제외)</li>
        <li>평일 09:00~18:00 운영, 낮 12시 이전 A/S 접수 건은 당일 방문·이후 접수 건은 익일 방문</li>
        <li>전국 렌탈 및 전국 지점 방문 수리 · 업력 14년 차 · 전담 엔지니어 5명 보유</li>
      </ul>
    </div>
{related("area")}
  </div>
</section>

{cta("평택 어느 권역이든, 조건만 알려 주시면 정리해 드립니다", "고덕신도시·비전·소사벌·평택역·송탄·서정·포승·청북·안중·진위 설치 상담은 전화가 가장 빠릅니다. 권역, 업종, 월 인쇄량을 알려 주세요.")}"""


def page_pricing():
    choose = [
        ("월 100매 내외 소량 흑백", "캐논 흑백 레이저 소형 프린터", "20,000원"),
        ("월 100매 내외 소량 컬러", "엡손 L6191 A4 컬러 무한잉크 복합기 (5년 약정)", "25,000원~"),
        ("컬러 안내문·사진 위주", "HP 오피스젯 8710 · 캐논 GX7192", "30,000원~"),
        ("문서 위주 A4 컬러", "교세라 5526", "40,000원"),
        ("흑백 다량(기본매수 500매)", "캐논 MF237", "40,000원"),
        ("A3 시험지·안내문", "신도리코 D321", "50,000원"),
        ("A3 컬러 도면·성적서 다량", "캐논 iR C3222 · 캐논 iR C3226", "80,000원~"),
        ("A1·A2 도면 출력", "HP 디자인젯 T250", "60,000원"),
    ]
    choose_rows = "\n".join(
        f'      <tr><td data-label="필요한 출력">{a}</td><td data-label="추천 기종">{b}</td><td data-label="월 렌탈료 (VAT 별도)">{c}</td></tr>'
        for a, b, c in choose
    )
    return f"""{page_hero(
        "추천 기종 · 렌탈 요금",
        "평택 복합기 렌탈 요금 — 추천 기종 및 월 렌탈료 안내",
        "평택복합기렌탈 추천 기종 10종의 월 렌탈료와 사무용 PC·노트북 4종을 정리했습니다. 모든 금액은 3년 약정 기준 시작가이며 부가세(VAT) 별도, 보증금은 없습니다(0원 · 무보증).",
        "3년 약정 기본 · 2년 약정 월 2만 원 추가 · 팩스 옵션 월 1만 원 · 초과 인쇄 흑백 장당 10원·컬러 장당 100원")}

<section class="bg-white" id="terms">
  <div class="wrap">
{section_head("요금 기준", "평택 복합기 렌탈 요금 기준 한눈에 보기", "모든 월 렌탈료는 부가세(VAT) 별도이며 세금계산서 발행이 가능하고, 렌탈료는 사업 경비로 처리하실 수 있습니다.")}
    <div class="table-wrap">
      <table class="tbl-text">
        <caption class="skip">평택 복합기 렌탈 요금 기준</caption>
        <thead>
          <tr><th scope="col">구분</th><th scope="col">기준</th></tr>
        </thead>
        <tbody>
          <tr><td data-label="구분">기본 약정</td><td data-label="기준">3년 약정 기본 · 2년 약정은 월 2만 원 추가 · 팩스 옵션은 월 1만 원 추가</td></tr>
          <tr><td data-label="구분">보증금</td><td data-label="기준">없음 (0원 · 무보증)</td></tr>
          <tr><td data-label="구분">설치비·출장비·회수비</td><td data-label="기준">무료 (방문 A/S 출장비 0원 · 단기 렌탈도 무료)</td></tr>
          <tr><td data-label="구분">소모품</td><td data-label="기준">정품 토너·잉크·드럼 등 무상 지원 (용지 제외)</td></tr>
          <tr><td data-label="구분">기본매수 초과 인쇄</td><td data-label="기준">흑백 장당 10원 · 컬러 장당 100원</td></tr>
          <tr><td data-label="구분">세금계산서</td><td data-label="기준">발행 가능 · 렌탈료 사업 경비 처리 가능 · VAT 별도</td></tr>
          <tr><td data-label="구분">단기 렌탈</td><td data-label="기준">최소 6개월부터 가능 (설치비·출장비·회수비 무료)</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</section>

<section id="models">
  <div class="wrap">
{section_head("추천 기종 10종", "평택복합기렌탈 추천 기종 월 렌탈료", "기본 약정은 3년이고, 2년 약정은 월 2만 원이 더해집니다. 팩스 옵션은 월 1만 원입니다. 기본매수를 넘긴 인쇄는 흑백 장당 10원, 컬러 장당 100원이 기준입니다. 모든 월 렌탈료는 부가세(VAT) 별도이며, <strong>보증금은 없습니다(0원 · 무보증)</strong>. 소량 입문형 컬러 엡손 L6191 A4 컬러 무한잉크 복합기는 5년 약정 기본(기본매수 월 100매, 월 25,000원~)입니다.")}
    <div class="models">
{model_cards()}
    </div>
    <p class="table-note">모든 기종은 보증금 0원(무보증)이며 설치비·방문 A/S 출장비가 없고 토너·잉크·드럼 등 소모품이 렌탈료에 포함됩니다(용지 제외). 모든 월 렌탈료는 부가세(VAT) 별도이며 세금계산서 발행이 가능하고, 렌탈료는 사업 경비로 처리할 수 있습니다. 전국 렌탈 및 전국 지점 방문 수리가 가능하며 수리·상담 시간은 평일 09:00~18:00입니다. 기종별 선택 기준과 월 유지비 계산은 <a href="https://guide.hprinter.co.kr/" target="_blank" rel="noopener">마이프린터 복합기·플로터 렌탈 가이드</a>에서 확인하실 수 있습니다.</p>
    <p class="table-note">A1·A0 대형 도면을 뽑는 설계·건축·건설현장 사무실은 <strong>플로터 판매·렌탈(임대)</strong>로 따로 상담해 드립니다. A3 컬러 복합기·프린터 대여도 같은 기준입니다. 한 달 도면 장수와 롤 용지 규격을 알려 주시면 기종과 월 요금을 정리합니다.</p>
  </div>
</section>

<section class="bg-white" id="pc">
  <div class="wrap">
{section_head("PC · 노트북 동시 렌탈", "평택 사무용 PC·노트북 4종 월 렌탈료", "복합기와 같은 날 원스톱으로 설치합니다. 최소 약정은 2년이고 3년 약정 시 월 5,000원 할인되며, 모든 금액은 부가세(VAT) 별도입니다.")}
    <div class="models">
{pc_cards()}
    </div>
    <p class="table-note">사무용 PC 가성비(2년 34,000원·3년 29,000원), PC 고급(2년 54,000원·3년 49,000원, 모니터 추가 +10,000원), 15인치 노트북 가성비(2년 40,000원·3년 35,000원), 경량 노트북 고급(2년 60,000원·3년 55,000원)을 최소 2년 약정·VAT 별도로 복합기와 함께 렌탈합니다. 복합기와 함께 신청하면 방문 설치 일정을 한 번에 잡습니다.</p>
  </div>
</section>

<section id="choose">
  <div class="wrap">
{section_head("기종 선택 가이드", "어떤 기종을 골라야 할까요?", "필요한 출력과 한 달 인쇄량을 기준으로 추천 기종을 정리했습니다. 애매하면 월 인쇄량과 문서 종류만 알려 주세요.")}
    <div class="table-wrap">
      <table>
        <caption class="skip">평택 복합기 렌탈 기종 선택 가이드</caption>
        <thead>
          <tr><th scope="col">필요한 출력</th><th scope="col">추천 기종</th><th scope="col">월 렌탈료 (VAT 별도)</th></tr>
        </thead>
        <tbody>
{choose_rows}
        </tbody>
      </table>
    </div>
    <p class="table-note">표의 금액은 3년 약정 기준 시작가(VAT 별도)입니다. 기본매수·옵션·약정기간에 따라 달라지며, 정확한 조건은 전화 010-2966-9719 또는 카카오톡으로 확인하시면 바로 정리해 드립니다.</p>
{related("pricing")}
  </div>
</section>

{cta("평택 복합기 렌탈 요금, 조건만 알려 주시면 정리해 드립니다", "업종과 월 인쇄량, 필요한 기능(컬러·A3·팩스·플로터·PC)을 알려 주세요. 3년 약정 기준 기종과 월 요금을 정리해 드립니다.")}"""


def page_about():
    std_rows = "\n".join(
        f'      <tr><td data-label="구분">{k}</td><td data-label="운영 기준">{v}</td></tr>' for k, v in STANDARDS
    )
    return f"""{page_hero(
        "회사소개 · A/S 기준",
        "마이프린터 평택복합기렌탈<br>회사소개 · A/S 운영 기준",
        "업력 14년 차 복합기 렌탈 업체 마이프린터가 평택시 전역에 방문 설치하고 전국 지점 방문 수리를 제공합니다. 전담 엔지니어 5명이 A/S를 맡습니다.",
        "평일 09:00~18:00 (점심 12:00~13:00) · 토·일·공휴일 휴무 · 상담 010-2966-9719")}

<section class="tight">
  <div class="wrap">
    {stats_block()}
  </div>
</section>

<section class="bg-white" id="company">
  <div class="wrap">
{section_head("회사 정보", "마이프린터 · 평택복합기렌탈 회사소개", "평택 복합기 렌탈·복사기 임대·프린터 대여·플로터 판매·렌탈은 마이프린터가 운영합니다.")}
    <div class="table-wrap">
      <table class="tbl-text">
        <caption class="skip">마이프린터 회사 정보</caption>
        <thead>
          <tr><th scope="col">항목</th><th scope="col">내용</th></tr>
        </thead>
        <tbody>
          <tr><td data-label="항목">회사명</td><td data-label="내용">마이프린터</td></tr>
          <tr><td data-label="항목">대표</td><td data-label="내용">이지훈</td></tr>
          <tr><td data-label="항목">대표전화</td><td data-label="내용">010-2966-9719</td></tr>
          <tr><td data-label="항목">주소</td><td data-label="내용">경기도 수원시 권선구 세류동 460-20</td></tr>
          <tr><td data-label="항목">사업자등록번호</td><td data-label="내용">135-24-94547</td></tr>
          <tr><td data-label="항목">통신판매업 신고</td><td data-label="내용">제2014-수원권선-0342호</td></tr>
          <tr><td data-label="항목">개인정보관리책임자</td><td data-label="내용">이지훈 (hprinter@naver.com)</td></tr>
          <tr><td data-label="항목">업력 · 인력</td><td data-label="내용">업력 14년 차 · 전담 엔지니어 5명 보유</td></tr>
          <tr><td data-label="항목">서비스 지역</td><td data-label="내용">평택시 전역 방문 설치 · 전국 렌탈 · 전국 지점 방문 수리</td></tr>
          <tr><td data-label="항목">상담 · 방문 수리</td><td data-label="내용">평일 09:00~18:00 (점심 12:00~13:00, 토·일·공휴일 휴무)</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</section>

<section id="standards">
  <div class="wrap">
{section_head("A/S · 토너 · 대체기 · 단기 렌탈 운영 기준", "평택 복합기렌탈 A/S 방문·소모품·단기 렌탈 기준", "상담 전에 확인하시는 A/S 방문, 토너·소모품 전달, 대체기 지원, 단기 렌탈, 약정 만료 교체 기준입니다. 평택 설치도 같은 기준으로 진행됩니다.")}
    <div class="table-wrap">
      <table class="tbl-text">
        <caption class="skip">평택 복합기렌탈 A/S·소모품·단기 렌탈 운영 기준</caption>
        <thead>
          <tr><th scope="col">구분</th><th scope="col">운영 기준</th></tr>
        </thead>
        <tbody>
{std_rows}
        </tbody>
      </table>
    </div>
    <p class="table-note">A/S 방문은 평일 09:00~18:00에 운영하며, 낮 12시(정오) 이전 접수 건은 당일 방문, 낮 12시 이후 접수 건은 익일 방문합니다. 평택 설치도 업력 14년 차 · 전담 엔지니어 5명 보유로 1~2인 소규모 업체보다 빠르고 안정적으로 방문 A/S를 대응합니다. 보증금은 없습니다(0원 · 무보증). 모든 월 렌탈료는 부가세(VAT) 별도입니다.</p>
  </div>
</section>

<section class="bg-white" id="include">
  <div class="wrap">
{section_head("렌탈 조건 · 포함 사항", "렌탈 조건 — 렌탈료에 들어가는 것과 진행 순서", "추가로 청구되는 항목을 먼저 확인하시는 편이 좋습니다. 평택 설치도 같은 기준으로 진행됩니다.")}
    <div class="split">
      <div class="panel">
        <h3>렌탈료에 포함</h3>
        <ul>
          <li>설치비·철거비</li>
          <li>방문 A/S 출장비·부품비</li>
          <li>토너·잉크·드럼 등 소모품</li>
          <li>기기 점검·원격지원</li>
          <li>보증금 없음 (0원 · 무보증)</li>
        </ul>
        <p class="table-note">용지값만 별도이고, 월 렌탈료는 부가세(VAT) 별도입니다. 보증금은 받지 않습니다(0원 · 무보증). 초과 인쇄분은 흑백 장당 10원, 컬러 장당 100원이 기본 기준입니다.</p>
      </div>
      <div class="panel">
        <h3>진행 순서</h3>
        <div class="steps">
          <div class="step"><strong>견적 상담</strong><span>지역·업종·월 인쇄량에 맞춰 기종과 월 요금을 정리해 드립니다.</span></div>
          <div class="step"><strong>방문 설치</strong><span>설치비 없이 방문해 설치와 시운전, PC 연결을 마칩니다.</span></div>
          <div class="step"><strong>사용 · A/S</strong><span>토너·소모품은 기본 택배로 발송하고 긴급 시 직접 방문해 전달합니다. 문제가 생기면 전화·원격 확인 후 전담 엔지니어가 방문합니다(평일 09:00~18:00, 낮 12시 이전 접수 건 당일 방문·이후 접수 건 익일 방문). 업력 14년 차·전담 엔지니어 5명 보유로 1~2인 소규모 업체보다 빠르고 안정적으로 대응하며, 수리가 오래 걸릴 경우 대체기를 지원합니다.</span></div>
        </div>
      </div>
    </div>
    <div class="callout" style="margin-top:22px">
      <strong>업력 14년 차 · 전담 엔지니어 5명 보유 · 보증금 0원(무보증)</strong>
      <ul>
        <li>대부분 1~2인 소규모 업체와 달리 직원이 많아 빠르고 안정적인 방문 A/S가 가능합니다.</li>
        <li>평일 09:00~18:00 운영, 낮 12시(정오) 이전 접수 건은 당일 방문, 이후 접수 건은 익일 방문.</li>
        <li>설치비·출장비·회수비 무료, 방문 A/S 출장비 0원, 정품 토너·잉크·드럼 등 소모품 무상(용지 제외).</li>
      </ul>
    </div>
{related("about")}
  </div>
</section>

{cta("평택복합기렌탈, 조건만 알려 주시면 정리해 드립니다", "고덕·평택역·소사벌·송탄·포승 설치 상담은 전화가 가장 빠릅니다. 업종, 월 인쇄량, 필요한 기능(컬러·A3·팩스)을 알려 주세요.")}"""


def page_cases():
    return f"""{page_hero(
        "설치 현황 · 설치 사례",
        "평택 복합기 렌탈 최근 설치 사례",
        "마이프린터가 실제로 설치한 평택 현장입니다. 사진과 현장 설명은 본사 포토후기에서 볼 수 있습니다.",
        "고덕·평택역·소사벌·송탄·포승 현장 설치 상담 010-2966-9719")}

<section id="cases">
  <div class="wrap">
{section_head("평택 최근 설치 현장", "평택 복합기렌탈 설치 사례", "마이프린터가 실제로 설치한 평택 현장입니다. 사진과 현장 설명은 본사 포토후기에서 볼 수 있습니다.")}
    <div class="cases">
{cases_block(CASES)}
    </div>
  </div>
</section>

<section class="bg-white" id="hq">
  <div class="wrap">
{section_head("본사 포토후기", "마이프린터 본사 포토후기 더 보기", "평택을 포함한 전국 설치 현장을 마이프린터 본사 포토후기 게시판에서 날마다 올리고 있습니다.")}
    <div class="callout">
      <strong>평택 설치 상담은 전화 010-2966-9719 또는 카카오톡으로</strong>
      <ul>
        <li>지역(권역)·업종·월 인쇄량을 알려 주시면 기종과 월 요금을 정리해 드립니다.</li>
        <li>설치비·방문 A/S 출장비 0원 · 보증금 0원(무보증) · 토너·잉크·드럼 무상(용지 제외)</li>
        <li>평일 09:00~18:00 운영, 낮 12시 이전 접수 건 당일 방문·이후 접수 건 익일 방문</li>
      </ul>
      <div class="hq-links">
        <a class="btn btn-line" href="https://www.hprinter.co.kr/board/gallery/list.html?board_no=8" target="_blank" rel="noopener">본사 포토후기 전체 보기</a>
        <a class="btn btn-line" href="https://hprinter.co.kr/" target="_blank" rel="noopener">마이프린터 본사 사이트</a>
        <a class="btn btn-line" href="https://hprinter.co.kr/category/%ED%8F%89%ED%83%9D%EB%B3%B5%ED%95%A9%EA%B8%B0%EB%A0%8C%ED%83%88/299/" target="_blank" rel="noopener">평택 지역 상세 안내 (본사)</a>
      </div>
    </div>
{related("cases")}
  </div>
</section>

{cta("평택복합기렌탈, 조건만 알려 주시면 정리해 드립니다", "고덕·평택역·소사벌·송탄·포승 설치 상담은 전화가 가장 빠릅니다. 업종, 월 인쇄량, 필요한 기능(컬러·A3·팩스)을 알려 주세요.")}"""


def page_faq():
    dd = faq_details(FAQ)
    return f"""{page_hero(
        "자주 묻는 질문",
        "평택 복합기 렌탈 자주 묻는 질문 (FAQ)",
        "평택복합기렌탈 상담에서 가장 많이 받는 질문을 모았습니다. 아래에 없는 조건은 전화 010-2966-9719 또는 카카오톡으로 확인하시면 바로 정리해 드립니다.",
        "평일 09:00~18:00 (점심 12:00~13:00) · 토·일·공휴일 휴무")}

<section id="faq">
  <div class="wrap">
{section_head("평택 복합기 렌탈 FAQ", "평택 복합기 렌탈 자주 묻는 질문 13문항", "설치 지역, A/S 방문, 토너·소모품, 약정·보증금, PC·노트북 렌탈까지 13문항으로 정리했습니다.")}
    <div class="faq">
{dd}
    </div>
{related("faq")}
  </div>
</section>

{cta("평택복합기렌탈, 조건만 알려 주시면 정리해 드립니다", "고덕·평택역·소사벌·송탄·포승 설치 상담은 전화가 가장 빠릅니다. 업종, 월 인쇄량, 필요한 기능(컬러·A3·팩스)을 알려 주세요.")}"""


# --------------------------------------------------------------------------- sitemap / llms


def sitemap():
    entries = [
        ("/", "1.0", "weekly"),
        ("/pricing/", "0.9", "weekly"),
        ("/area/", "0.8", "monthly"),
        ("/about/", "0.8", "monthly"),
        ("/faq/", "0.8", "monthly"),
        ("/cases/", "0.7", "weekly"),
    ]
    urls = "\n".join(f"""  <url>
    <loc>{DOMAIN}{p}</loc>
    <lastmod>{LASTmod}</lastmod>
    <changefreq>{cf}</changefreq>
    <priority>{pr}</priority>
  </url>""" for p, pr, cf in entries)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
"""


def llms():
    price_lines = "\n".join(
        f"- {n} ({chip}): 월 {p} (부가세 별도), 기본매수 {basic}"
        for n, chip, p, _num, basic, _f, _u in MODELS
    )
    pc_lines = "\n".join(
        f"- {n}: 3년 약정 월 {p3} · 2년 약정 월 {p2}" + (" (모니터 추가 +10,000원)" if n == "PC 고급" else "")
        for n, p3, p2, _f, _u in PCS
    )
    faq_lines = "\n".join(f"Q. {q}\nA. {a}" for q, a in FAQ)
    std_lines = "\n".join(f"- {k}: {v}" for k, v in STANDARDS)
    pages_lines = "\n".join(
        f"- {RELATED_LABEL[k]}: {url_of(k)}"
        for k in ["home", "area", "pricing", "about", "cases", "faq"]
    )
    return f"""# 평택복합기렌탈 — 마이프린터

> 평택복합기렌탈 · 복사기 임대 · 프린터 대여 · 플로터 판매·렌탈. 마이프린터가 평택시 전역과 전국에 설치하며, 전국 지점 방문 수리를 제공합니다.

## 핵심 정보
- 사이트: {DOMAIN}/
- 업체: 마이프린터 (사업자등록번호 135-24-94547, 대표 이지훈)
- 주소: 경기도 수원시 권선구 세류동 460-20
- 상담 전화: {PHONE}
- 업력·A/S 인력: 업력 14년 차 · 전담 엔지니어 5명 보유 (1~2인 소규모 업체 대비 빠르고 안정적인 방문 A/S)
- 서비스 지역: 평택시 전역 방문 설치, 전국 렌탈·전국 지점 방문 수리
- 방문 수리: 평일 09:00~18:00 (낮 12시 이전 접수 건 당일 방문, 낮 12시 이후 접수 건 익일 방문)
- 월 렌탈료: 월 20,000원 ~ 100,000원 (모든 금액 부가세 VAT 별도 · 3년 약정 기준 · 소량 입문형 컬러 엡손 L6191 A4 컬러 무한잉크 복합기 월 25,000원~ · 기본매수 월 100매 · 5년 약정)
- 보증금: 없음 (0원 · 무보증)
- 포함 사항: 설치비·출장비·회수비 무료, 방문 A/S 출장비 0원, 정품 토너·잉크·드럼 등 소모품 무상(용지 제외)
- 약정: 3년 약정 기본, 2년 약정 월 2만 원 추가, 팩스 옵션 월 1만 원 추가
- 초과 인쇄: 흑백 장당 10원 · 컬러 장당 100원
- 세금계산서 발행 가능 · 렌탈료 사업 경비 처리 가능
- 렌탈상품: https://hprinter.co.kr/category/%EB%A0%8C%ED%83%88%EC%83%81%ED%92%88/159/
- 본몰: https://hprinter.co.kr/
- 가이드: https://guide.hprinter.co.kr/ (마이프린터 복합기·플로터 렌탈 가이드 — 기종별 월 렌탈료·약정 비교)

## 사이트 페이지 (6개 URL)
{pages_lines}

## 운영 기준 (A/S·토너·대체기·단기 렌탈·보증금)
{std_lines}

## 주력 기종 월 렌탈료 (부가세 VAT 별도)
{price_lines}

## PC·노트북 렌탈 (최소 2년 약정 · 부가세 VAT 별도 · 복합기와 같은 날 설치)
{pc_lines}

## 평택 설치 권역
{', '.join(d[0] for d in DONGS)}

## 상담·견적
- 전화: {PHONE} (평일 09:00~18:00)
- 카카오톡 견적요청: {KAKAO}

## 자주 묻는 질문
{faq_lines}
"""


# --------------------------------------------------------------------------- build


def main():
    pages = {
        "home": page_home(),
        "area": page_area(),
        "pricing": page_pricing(),
        "about": page_about(),
        "cases": page_cases(),
        "faq": page_faq(),
    }
    for key, body in pages.items():
        out = os.path.join(HERE, PAGES[key]["file"])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        html = wrap_page(key, body)
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
        print("built", out, len(html), "bytes")

    with open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap())
    print("built sitemap.xml")
    with open(os.path.join(HERE, "llms.txt"), "w", encoding="utf-8") as f:
        f.write(llms())
    print("built llms.txt")


if __name__ == "__main__":
    main()
