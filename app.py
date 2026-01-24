import streamlit as st
import pandas as pd
from datetime import datetime

# [i-SIA D1.1] DEV 환경 설정 - Landscape 원칙 준수
st.set_page_config(page_title="i-SIA DEV Console (D1.1)", layout="wide")

# CSS: R1.0 Baseline 디자인 규격 복제 [cite: 97]
st.markdown("""
    <style>
    .dev-banner { background-color: #ff4b4b; color: white; padding: 5px; text-align: center; font-size: 0.8rem; font-weight: bold; }
    .news-category { font-size: 0.9rem; font-weight: bold; color: #333; }
    .news-sub { font-size: 0.8rem; color: #888; } /* 종목 외 옅은 회색 [cite: 97] */
    .news-media { font-size: 0.8rem; color: #bbb; } /* 매체이름 아주 옅은 회색 [cite: 97] */
    .news-item { border-bottom: 1px solid #eee; padding: 12px 0; margin-bottom: 0.5rem; } /* 0.5줄 간격 [cite: 94] */
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 4px; }
    .date-line { border-top: 1px solid #ddd; margin: 20px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -12px; font-size: 0.8rem; color: #666; }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="dev-banner">▲ DEVELOPMENT ENVIRONMENT (D1.1) - UAT ONLY ▲</div>', unsafe_allow_html=True)

# 1. 사이드바: Adm 영역 (화면 왼쪽 배치) [cite: 87]
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    st.info("R1.0 Baseline 기반 개발 환경")
    st.divider()
    stocks = st.multiselect("종목/테마 관리", ["알테오젠", "한미반도체", "삼천당제약", "ABL바이오", "조선"], default=["알테오젠", "한미반도체", "삼천당제약", "ABL바이오", "조선"])

# 2. 메인 화면 (R1.0 UI 복제) [cite: 88, 90]
st.title("🚀 Jonggwon's Integrated Intel v13.6")

# 소팅 기능 [cite: 90]
c1, c2, c3 = st.columns(3)
with c1: st.selectbox("종목 필터", ["전체"] + stocks)
with c2: st.selectbox("뉴스 필터", ["전체", "긴급", "일반"])
with c3: st.selectbox("정렬", ["최근 수집순", "원천뉴스 일시"])

# 최근 4일간 데이터베이스 (D1.1 검증용 실데이터) [cite: 117-125]
news_data = [
    {"date": "2026. 01. 24", "stock": "조선", "cat": "일반뉴스", "time": "10:00", "media": "에너지신문", "title": "조선 3사 브랜드 평판 분석... 한화오션, HD현대중공업 상위 랭크", "grade": "C"},
    {"date": "2026. 01. 23", "stock": "ABL바이오", "cat": "일반뉴스", "time": "09:30", "media": "이데일리", "title": "이중항체 ADC 'ABL206' 美 임상 1상 IND 승인 완료", "grade": "A"},
    {"date": "2026. 01. 22", "stock": "삼천당제약", "cat": "긴급속보", "time": "12:40", "media": "조선비즈", "title": "🚨 [속보] 日 제약사와 경구용 GLP-1 비만치료제 기술수출 계약 체결", "grade": "S"},
    {"date": "2026. 01. 22", "stock": "한미반도체", "cat": "일반뉴스", "time": "15:30", "media": "머니S", "title": "AI 메모리 대응 싱가포르 현지 법인 '한미싱가포르' 설립 결정", "grade": "B"},
    {"date": "2026. 01. 21", "stock": "알테오젠", "cat": "긴급속보", "time": "15:30", "media": "머니투데이", "title": "🚨 [공시] GSK 자회사 테사로와 4,200억 규모 SC 기술수출 계약 체결", "grade": "S"},
]

# 뉴스 게시판 렌더링 [cite: 91-98]
current_date = ""
for item in news_data:
    if item['date'] != current_date:
        current_date = item['date']
        st.markdown(f'<div class="date-line"><span class="date-label">{current_date} (수집일 기준)</span></div>', unsafe_allow_html=True) [cite: 92]
    
    st.markdown(f"""
        <div class="news-item">
            <div>
                <span class="news-category">[{item['stock']}]</span> 
                <span class="news-sub">{item['cat']} | {item['date']} {item['time']} </span>
                <span class="news-media">{item['media']}</span>
            </div>
            <div class="headline">{item['title']}</div>
        </div>
    """, unsafe_allow_html=True) [cite: 96, 98]
    
